import json
import threading
import time
from pathlib import Path

import pytest
import responses as rsps_lib
from openfeature.exception import FlagNotFoundError, GeneralError
from openfeature.provider import ProviderStatus

from dynatrace.openfeature import DynatraceProvider
from dynatrace.openfeature._cdn import (
    MAX_FETCH_DURATION_S,
    CdnFetcher,
    FetchResult,
)
from dynatrace.openfeature.options import DynatraceProviderOptions
from dynatrace.openfeature.provider import (
    _GRACE_PERIOD_S,
    _POLL_INTERVAL_S,
    _SSE_CONNECTED_POLL_INTERVAL_S,
)

_KEY = "dt01.server_us_abcdef1234.de848e97a9cc4cc78aae568e65f49a9d_a1b2c3d4e5"
_CDN_URL = "https://cdn.us.fm.dynatrace.com/server/" + _KEY + ".json"
_FIXTURE = Path(__file__).parent / "fixtures" / "flag-config.json"


def _fast_fetcher(key: str = _KEY) -> CdnFetcher:
    return CdnFetcher(DynatraceProviderOptions.from_sdk_key(key))


def _make_provider(
    grace_s: float = 60.0,
    poll_s: float = 600.0,
) -> DynatraceProvider:
    provider = DynatraceProvider(
        _KEY,
        fetcher=_fast_fetcher(),
        poll_interval_s=poll_s,
    )
    provider._grace_period_s = grace_s
    return provider


def _wait_for_state(
    provider: DynatraceProvider,
    expected: ProviderStatus,
    timeout_s: float = 3.0,
) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline and provider._state != expected:
        time.sleep(0.02)
    assert provider._state == expected, f"never reached {expected}"


class TestInitialize:
    @rsps_lib.activate
    def test_successful_init_sets_ready(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider()
        p.initialize()
        assert p._state == ProviderStatus.READY
        p.shutdown()

    @pytest.mark.parametrize(
        ("status", "body", "match"),
        [(404, None, "HTTP 404"), (200, "", "empty")],
        ids=["http-error", "empty-body"],
    )
    @rsps_lib.activate
    def test_init_failure_raises(
        self, status: int, body: str | None, match: str
    ) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=body, status=status)
        p = _make_provider()
        with pytest.raises(GeneralError, match=match):
            p.initialize()

    @rsps_lib.activate
    def test_init_fetch_is_capped_at_two_attempts(self) -> None:
        for _ in range(4):
            rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        p = _make_provider()
        with pytest.raises(GeneralError, match="HTTP 500"):
            p.initialize()
        assert len(rsps_lib.calls) == 2
        p.shutdown()

    @rsps_lib.activate
    def test_init_failure_enters_error_and_keeps_polling(self) -> None:
        # providers.md 2.4: init fails fast but is not terminal; provider goes ERROR and the polling timer retries
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=404)
        p = _make_provider()
        with pytest.raises(GeneralError, match="HTTP 404"):
            p.initialize()
        assert p._state == ProviderStatus.ERROR
        assert p._poller is not None
        p.shutdown()

    @rsps_lib.activate
    def test_init_auth_failure_keeps_retrying(self) -> None:
        # no FATAL state (providers.md 4): a 401 is recoverable, so the provider must still be polling after it
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=401)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05)
        with pytest.raises(GeneralError, match="HTTP 401"):
            p.initialize()
        assert p._state == ProviderStatus.ERROR
        _wait_for_state(p, ProviderStatus.READY)
        p.shutdown()

    @rsps_lib.activate
    def test_recovers_to_ready_when_a_later_poll_succeeds(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05)
        with pytest.raises(GeneralError, match="HTTP 500"):
            p.initialize()
        assert p._state == ProviderStatus.ERROR
        _wait_for_state(p, ProviderStatus.READY)
        # the recovered config is live, not just the state flag
        assert p.resolve_boolean_details("my-bool-flag", False).value is True
        p.shutdown()

    @rsps_lib.activate
    def test_rejected_init_config_does_not_leave_validators_behind(self) -> None:
        # the 200 carries validators but the body never reaches the store; if they survived the recovery poll would 304 over an empty store
        rsps_lib.add(
            rsps_lib.GET,
            _CDN_URL,
            body='{"flags": 5}',
            status=200,
            headers={"ETag": '"v1"'},
        )
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05)
        with pytest.raises(GeneralError, match="invalid"):
            p.initialize()
        assert p._state == ProviderStatus.ERROR
        _wait_for_state(p, ProviderStatus.READY)
        assert p.resolve_boolean_details("my-bool-flag", False).value is True
        # The recovery poll asked for the full body, not a revalidation.
        assert rsps_lib.calls[1].request.headers.get("If-None-Match") is None
        p.shutdown()

    @pytest.mark.parametrize("body", ['{"flags": 5}', ""], ids=["invalid", "empty"])
    @rsps_lib.activate
    def test_rejected_poll_config_keeps_the_applied_validators(self, body: str) -> None:
        rsps_lib.add(
            rsps_lib.GET,
            _CDN_URL,
            body=_FIXTURE.read_text(),
            status=200,
            headers={"ETag": '"v1"'},
        )
        rsps_lib.add(
            rsps_lib.GET,
            _CDN_URL,
            body=body,
            status=200,
            headers={"ETag": '"v2"'},
        )
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05)
        p.initialize()
        deadline = time.monotonic() + 3.0
        while time.monotonic() < deadline and len(rsps_lib.calls) < 3:
            time.sleep(0.02)
        assert len(rsps_lib.calls) >= 3
        # the next poll revalidates the applied config, not the rejected one
        assert rsps_lib.calls[2].request.headers.get("If-None-Match") == '"v1"'
        p.shutdown()


class TestPollIntervals:
    def test_rejects_poll_interval_below_max_fetch_duration(self) -> None:
        # The default 10s interval must stay above the 8.12s worst-case fetch.
        with pytest.raises(ValueError, match="maximum fetch duration"):
            DynatraceProvider(_KEY, poll_interval_s=MAX_FETCH_DURATION_S)

    def test_accepts_poll_interval_above_max_fetch_duration(self) -> None:
        p = DynatraceProvider(_KEY, poll_interval_s=MAX_FETCH_DURATION_S + 0.01)
        p.shutdown()

    def test_both_default_cadences_exceed_the_max_fetch_duration(self) -> None:
        # providers.md 2.1: a poll must not outlive its interval
        assert _POLL_INTERVAL_S > MAX_FETCH_DURATION_S
        assert _SSE_CONNECTED_POLL_INTERVAL_S > MAX_FETCH_DURATION_S

    def test_the_provider_uses_the_default_cadences(self) -> None:
        p = DynatraceProvider(_KEY)
        assert p._poll_interval_s == _POLL_INTERVAL_S
        assert p._sse_connected_poll_interval_s == _SSE_CONNECTED_POLL_INTERVAL_S
        assert p._grace_period_s == _GRACE_PERIOD_S
        p.shutdown()


class TestEnvVars:
    def test_sdk_key_from_env(self, env: dict[str, str]) -> None:
        env["DT_FM_SDK_KEY"] = _KEY
        p = DynatraceProvider()
        assert p._options.cdn_url == _CDN_URL
        p.shutdown()

    def test_missing_sdk_key_names_env_var(self) -> None:
        with pytest.raises(ValueError, match="DT_FM_SDK_KEY"):
            DynatraceProvider()

    def test_invalid_env_origin_fails_construction(self, env: dict[str, str]) -> None:
        env["DT_FM_CONFIG_ORIGIN"] = "ftp://cdn.example.com"
        with pytest.raises(ValueError, match="DT_FM_CONFIG_ORIGIN must use http"):
            DynatraceProvider(_KEY)

    @pytest.mark.parametrize(
        ("value", "sse_enabled"),
        [
            ("true", False),
            (" TRUE ", False),
            ("false", True),
            ("False", True),
            ("", True),
            ("  ", True),
        ],
    )
    def test_sse_disabled_from_env(
        self, env: dict[str, str], value: str, sse_enabled: bool
    ) -> None:
        env["DT_FM_SSE_DISABLED"] = value
        p = DynatraceProvider(_KEY)
        assert p._sse_enabled is sse_enabled
        p.shutdown()

    def test_sse_enabled_by_default(self) -> None:
        p = DynatraceProvider(_KEY)
        assert p._sse_enabled is True
        p.shutdown()

    @pytest.mark.parametrize("disable_sse", [True, False])
    def test_code_disable_sse_wins_over_env(
        self, env: dict[str, str], disable_sse: bool
    ) -> None:
        env["DT_FM_SSE_DISABLED"] = str(not disable_sse).lower()
        p = DynatraceProvider(_KEY, disable_sse=disable_sse)
        assert p._sse_enabled is not disable_sse
        p.shutdown()

    @pytest.mark.parametrize("value", ["yes", "1", "off"])
    def test_invalid_sse_disabled_fails_construction(
        self, env: dict[str, str], value: str
    ) -> None:
        env["DT_FM_SSE_DISABLED"] = value
        with pytest.raises(ValueError, match="DT_FM_SSE_DISABLED must be"):
            DynatraceProvider(_KEY)


class TestEvaluation:
    def setup_method(self) -> None:
        rsps_lib.start()
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        self._provider = _make_provider()
        self._provider.initialize()

    def teardown_method(self) -> None:
        self._provider.shutdown()
        rsps_lib.stop()
        rsps_lib.reset()

    def test_boolean_evaluation(self) -> None:
        result = self._provider.resolve_boolean_details("my-bool-flag", False)
        assert result.value is True

    def test_string_evaluation(self) -> None:
        result = self._provider.resolve_string_details("my-string-flag", "default")
        assert result.value == "world"

    def test_integer_evaluation(self) -> None:
        result = self._provider.resolve_integer_details("my-int-flag", 0)
        assert result.value == 42

    def test_float_evaluation(self) -> None:
        result = self._provider.resolve_float_details("my-float-flag", 0.0)
        assert abs(result.value - 3.14) < 0.001

    def test_object_evaluation(self) -> None:
        result = self._provider.resolve_object_details("my-obj-flag", {})
        assert result.value == {"key": "value"}

    def test_unknown_flag_raises_not_found(self) -> None:
        with pytest.raises(FlagNotFoundError):
            self._provider.resolve_boolean_details("no-such-flag", False)

    def test_flag_not_found_before_init(self) -> None:
        p = DynatraceProvider(_KEY, fetcher=_fast_fetcher())
        with pytest.raises(FlagNotFoundError):
            p.resolve_boolean_details("my-bool-flag", False)


class TestStateMachine:
    @rsps_lib.activate
    def test_ready_to_stale_on_poll_failure(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        # poll_s=2.0 lets the retry cycle finish before the next tick; the realistic STALE trigger is exhausted 5xx retries
        p = _make_provider(poll_s=2.0, grace_s=60.0)
        p.initialize()
        stale_event = threading.Event()
        # register a stale listener
        original = p.emit_provider_stale

        def on_stale(details: object) -> None:
            original(details)  # type: ignore[arg-type]
            stale_event.set()

        p.emit_provider_stale = on_stale  # type: ignore[method-assign]
        # 5x 500 exhausts the retry budget before the next tick cancels the poll
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        assert stale_event.wait(timeout=5.0), "never transitioned to STALE"
        assert p._state == ProviderStatus.STALE
        p.shutdown()

    @rsps_lib.activate
    def test_stale_to_ready_on_recovery(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05, grace_s=60.0)
        p.initialize()
        # force to STALE
        ready_event = threading.Event()
        original = p.emit_provider_ready

        def on_ready(details: object) -> None:
            original(details)  # type: ignore[arg-type]
            ready_event.set()

        p.emit_provider_ready = on_ready  # type: ignore[method-assign]
        with p._lock:
            p._state = ProviderStatus.STALE
        # next poll succeeds
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=304)
        assert ready_event.wait(timeout=3.0), "never recovered to READY"
        assert p._state == ProviderStatus.READY
        p.shutdown()

    @rsps_lib.activate
    def test_stale_to_error_after_grace(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=600.0, grace_s=0.05)
        p.initialize()
        error_event = threading.Event()
        original = p.emit_provider_error

        def on_error(details: object) -> None:
            original(details)  # type: ignore[arg-type]
            error_event.set()

        p.emit_provider_error = on_error  # type: ignore[method-assign]
        with p._lock:
            p._state = ProviderStatus.STALE
            p._start_grace_timer()
        assert error_event.wait(timeout=2.0), "never transitioned to ERROR"
        assert p._state == ProviderStatus.ERROR
        p.shutdown()

    @rsps_lib.activate
    def test_config_changed_event_emitted(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider(poll_s=0.05)
        p.initialize()
        changed_event = threading.Event()
        original = p.emit_provider_configuration_changed

        def on_changed(details: object) -> None:
            original(details)  # type: ignore[arg-type]
            changed_event.set()

        p.emit_provider_configuration_changed = on_changed  # type: ignore[method-assign]
        # return config with a new flag
        new_config = json.loads(_FIXTURE.read_text())
        new_config["flags"]["new-flag"] = {
            "state": "ENABLED",
            "defaultVariant": "v",
            "variants": {"v": True},
        }
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=json.dumps(new_config), status=200)
        assert changed_event.wait(timeout=3.0), "config_changed never fired"
        p.shutdown()


class TestShutdown:
    @rsps_lib.activate
    def test_idempotent_shutdown(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider()
        p.initialize()
        p.shutdown()
        p.shutdown()  # second call must not raise
        assert p._state == ProviderStatus.NOT_READY


class _BlockingFetcher:
    """Fetcher whose fetch() blocks until released, to exercise the
    initialize()/shutdown() race."""

    def __init__(self, body: str) -> None:
        self._body = body
        self.fetch_started = threading.Event()
        self.release = threading.Event()

    def fetch(self, cancel: threading.Event | None = None) -> FetchResult:
        self.fetch_started.set()
        self.release.wait(timeout=5.0)
        return FetchResult(200, self._body, None, None)

    def commit(self) -> None:
        pass


class TestInitShutdownRace:
    @rsps_lib.activate
    def test_repeated_initialize_is_a_no_op(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider()
        p.initialize()
        poller = p._poller
        p.initialize()
        # no second fetch, and the running poller is kept
        assert len(rsps_lib.calls) == 1
        assert p._poller is poller
        assert p._state == ProviderStatus.READY
        p.shutdown()

    @rsps_lib.activate
    def test_repeated_initialize_while_recovering_is_a_no_op(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, status=500)
        p = _make_provider()
        with pytest.raises(GeneralError, match="HTTP 500"):
            p.initialize()
        poller = p._poller
        requests_before = len(rsps_lib.calls)
        p.initialize()
        # the recovery poller keeps running; no second initial fetch
        assert len(rsps_lib.calls) == requests_before
        assert p._poller is poller
        assert p._state == ProviderStatus.ERROR
        p.shutdown()

    @rsps_lib.activate
    def test_initialize_after_shutdown_runs_again(self) -> None:
        rsps_lib.add(rsps_lib.GET, _CDN_URL, body=_FIXTURE.read_text(), status=200)
        p = _make_provider()
        p.initialize()
        p.shutdown()
        p.initialize()
        assert len(rsps_lib.calls) == 2
        assert p._state == ProviderStatus.READY
        p.shutdown()

    def test_shutdown_during_initialize_is_not_overwritten(self) -> None:
        fetcher = _BlockingFetcher(_FIXTURE.read_text())
        p = DynatraceProvider(_KEY, fetcher=fetcher, poll_interval_s=600.0)

        init_thread = threading.Thread(target=p.initialize)
        init_thread.start()

        # shutdown() lands while initialize()'s fetch is still in flight.
        assert fetcher.fetch_started.wait(timeout=5.0)
        p.shutdown()
        # let the in-flight fetch return and attempt to commit READY.
        fetcher.release.set()
        init_thread.join(timeout=5.0)

        assert not init_thread.is_alive()
        # the shutdown must win: no poller resurrected, state stays NOT_READY.
        assert p._state == ProviderStatus.NOT_READY
        assert p._poller is None
