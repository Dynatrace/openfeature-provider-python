# Changelog

## [0.5.0](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.4.0...v0.5.0) (2026-12-23)


### ⚠ BREAKING CHANGES

* remove grace_period_s and poll_interval_s ([#60](https://github.com/Dynatrace/openfeature-provider-python/issues/60))

### 🐛 Bug Fixes

* remove grace_period_s and poll_interval_s ([#60](https://github.com/Dynatrace/openfeature-provider-python/issues/60)) ([b267747](https://github.com/Dynatrace/openfeature-provider-python/commit/b26774754dbf7f7bfd499f85911c838054e84377))


### 🧹 Chore

* remove one-off release-as overrides ([#55](https://github.com/Dynatrace/openfeature-provider-python/issues/55)) ([d67da01](https://github.com/Dynatrace/openfeature-provider-python/commit/d67da013bb5e706c2be0024569556245e647b809))

## [0.4.0](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.3.1...v0.4.0) (2026-12-03)


### ✨ New Features

* read provider config from environment variables (ref: AI-1638) ([#46](https://github.com/Dynatrace/openfeature-provider-python/issues/46)) ([614abc5](https://github.com/Dynatrace/openfeature-provider-python/commit/614abc54f0e3ab04eeb602d65d27380506cfe1f4))
* send per-evaluation flag version in metrics ([#51](https://github.com/Dynatrace/openfeature-provider-python/issues/51)) ([addf26e](https://github.com/Dynatrace/openfeature-provider-python/commit/addf26e63b1aec0d0555ef03301e5f27ff2f7c2f))


### 🐛 Bug Fixes

* **deps:** bump semver from 3.0.4 to 3.1.3 ([#52](https://github.com/Dynatrace/openfeature-provider-python/issues/52)) ([5b5bfc4](https://github.com/Dynatrace/openfeature-provider-python/commit/5b5bfc415fb8362c7bb2b8d8c8337d8b1364520c))
* e2e background steps adjustments ([#47](https://github.com/Dynatrace/openfeature-provider-python/issues/47)) ([e220147](https://github.com/Dynatrace/openfeature-provider-python/commit/e220147be586374de827adcb92cf87190ee5a9a8))


### 🧹 Chore

* **deps-dev:** bump mypy from 1.20.2 to 2.4.1 ([#40](https://github.com/Dynatrace/openfeature-provider-python/issues/40)) ([6ab6a01](https://github.com/Dynatrace/openfeature-provider-python/commit/6ab6a01fbae15d25a68221e67767d2e2ab420101))
* **deps-dev:** bump pytest-bdd from 8.1.0 to 9.0.1 ([#41](https://github.com/Dynatrace/openfeature-provider-python/issues/41)) ([b0eb8e1](https://github.com/Dynatrace/openfeature-provider-python/commit/b0eb8e1e1dbb04ec77e28a43e0c4994e8278d8ce))
* **deps-dev:** bump types-requests from 2.33.0.20260513 to 2.33.0.20261030 ([#42](https://github.com/Dynatrace/openfeature-provider-python/issues/42)) ([ada9cab](https://github.com/Dynatrace/openfeature-provider-python/commit/ada9cab0989e423c241103d75c265ab5e5d7ed98))
* **deps-dev:** update uv-build requirement from ~=0.10.0 to &gt;=0.10,&lt;0.14 ([#43](https://github.com/Dynatrace/openfeature-provider-python/issues/43)) ([cc51bff](https://github.com/Dynatrace/openfeature-provider-python/commit/cc51bff95654811bf9d61cf6115f16b8f623d823))
* **deps:** bump urllib3 from 2.7.0 to 2.8.0 ([#25](https://github.com/Dynatrace/openfeature-provider-python/issues/25)) ([4bb0c06](https://github.com/Dynatrace/openfeature-provider-python/commit/4bb0c0630b18bd45423e7cf9681ddede8f61989d))
* drop alpha prerelease; release-as next minor ([#54](https://github.com/Dynatrace/openfeature-provider-python/issues/54)) ([e2aceef](https://github.com/Dynatrace/openfeature-provider-python/commit/e2aceef9faceef23db17403cd67a01895f8b7d0d))
* fix ci dead-end if no releases ([#44](https://github.com/Dynatrace/openfeature-provider-python/issues/44)) ([9712671](https://github.com/Dynatrace/openfeature-provider-python/commit/9712671bc2e8e091e1d1288c7547e7895ba38a6c))

## [0.3.1](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.3.0...v0.3.1) (2026-11-16)


### ✨ New Features

* introduce SSE (ref AI-984) ([#28](https://github.com/Dynatrace/openfeature-provider-python/issues/28)) ([6b5fedc](https://github.com/Dynatrace/openfeature-provider-python/commit/6b5fedcad1c1f35bb4ebfa03a1bf1090be9519a9))


### 🧹 Chore

* **deps:** bump virtualenv from 21.3.3 to 21.14.13 ([#29](https://github.com/Dynatrace/openfeature-provider-python/issues/29)) ([fd844e2](https://github.com/Dynatrace/openfeature-provider-python/commit/fd844e242018dee12993a60b8b2abd16eb2e428a))

## [0.3.0](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.2.0...v0.3.0) (2026-11-06)


### ⚠ BREAKING CHANGES

* update flagd-core to the latest major ([#31](https://github.com/Dynatrace/openfeature-provider-python/issues/31))

### ✨ New Features

* update flagd-core to the latest major ([#31](https://github.com/Dynatrace/openfeature-provider-python/issues/31)) ([a2b6d55](https://github.com/Dynatrace/openfeature-provider-python/commit/a2b6d55793508d2e9a64ee5d52d29e9b46eaf64b))


### 🐛 Bug Fixes

* bound CDN fetch duration and skip contended poll ticks ([#24](https://github.com/Dynatrace/openfeature-provider-python/issues/24)) ([ccc4e80](https://github.com/Dynatrace/openfeature-provider-python/commit/ccc4e8052f704e3620db036eb34b917d3e6d5807))


### 🧹 Chore

* **deps:** bump certifi from 2026.4.22 to 2026.10.18 ([#30](https://github.com/Dynatrace/openfeature-provider-python/issues/30)) ([b6ff679](https://github.com/Dynatrace/openfeature-provider-python/commit/b6ff679d0ac9bf34dd8f697e4608c045e7efd749))


### 📚 Documentation

* align README with the standard provider format ([#22](https://github.com/Dynatrace/openfeature-provider-python/issues/22)) ([8ec3621](https://github.com/Dynatrace/openfeature-provider-python/commit/8ec36219b04e019c041ae35b49c3327538180619))

## [0.2.0](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.1.1...v0.2.0) (2026-08-27)


### ⚠ BREAKING CHANGES

* rename metrics_url to metrics_origin, accept origin-only value ([#20](https://github.com/Dynatrace/openfeature-provider-python/issues/20))

### ✨ New Features

* rename metrics_url to metrics_origin, accept origin-only value ([#20](https://github.com/Dynatrace/openfeature-provider-python/issues/20)) ([81f336e](https://github.com/Dynatrace/openfeature-provider-python/commit/81f336e9534ebb5b6f4311f1cb9edc4a592690f4))

## [0.1.1](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.1.0...v0.1.1) (2026-08-18)


### 🐛 Bug Fixes

* preserve IPv6 brackets when normalising config_origin ([#17](https://github.com/Dynatrace/openfeature-provider-python/issues/17)) ([49b0dec](https://github.com/Dynatrace/openfeature-provider-python/commit/49b0decf382c9fd2185e7ffe87e029a88e26d580))

## [0.1.0](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.0.4...v0.1.0) (2026-08-17)


### ⚠ BREAKING CHANGES

* rename cdn_base_url to config_origin, accept origin-only value ([#14](https://github.com/Dynatrace/openfeature-provider-python/issues/14))

### ✨ New Features

* rename cdn_base_url to config_origin, accept origin-only value ([#14](https://github.com/Dynatrace/openfeature-provider-python/issues/14)) ([94e5e31](https://github.com/Dynatrace/openfeature-provider-python/commit/94e5e3146a5660e9cbb1d06aee8ffbeb665d2fb6))

## [0.0.4](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.0.3...v0.0.4) (2026-07-10)


### 🐛 Bug Fixes

* update readme ([7d97045](https://github.com/Dynatrace/openfeature-provider-python/commit/7d97045d3f102478d9ab35f26d3e35fae0165e04))

## [0.0.3](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.0.2...v0.0.3) (2026-06-09)


### ✨ New Features

* add evaluation metrics aggregation, hook, and flusher ([#9](https://github.com/Dynatrace/openfeature-provider-python/issues/9)) ([b11fcff](https://github.com/Dynatrace/openfeature-provider-python/commit/b11fcffeb9764279b178cff284ba12307196349f))

## [0.0.2](https://github.com/Dynatrace/openfeature-provider-python/compare/v0.0.1...v0.0.2) (2026-06-04)


### ✨ New Features

* CdnFetcher and PollingManager ([#3](https://github.com/Dynatrace/openfeature-provider-python/issues/3)) ([6e8d1dd](https://github.com/Dynatrace/openfeature-provider-python/commit/6e8d1dd2b4784da786c8e37cb05facc50d49b836))
* DynatraceProvider with state machine and events ([#4](https://github.com/Dynatrace/openfeature-provider-python/issues/4)) ([4d53fb7](https://github.com/Dynatrace/openfeature-provider-python/commit/4d53fb7fe033b1efa0546279cd7aa087fe3a5801))
* DynatraceProviderOptions and RetryStrategy ([#2](https://github.com/Dynatrace/openfeature-provider-python/issues/2)) ([134f6ff](https://github.com/Dynatrace/openfeature-provider-python/commit/134f6ff66dd0bbd2da076d0822b64094a9d715df))
* initial project scaffold ([#1](https://github.com/Dynatrace/openfeature-provider-python/issues/1)) ([1d49d78](https://github.com/Dynatrace/openfeature-provider-python/commit/1d49d78fb14b806ef309344f29ca02325726ca37))


### 🧹 Chore

* fix pinned publish sha ([b111c97](https://github.com/Dynatrace/openfeature-provider-python/commit/b111c97397396e1c6dc0053cfd6497aba34e696c))
* publishing ([#8](https://github.com/Dynatrace/openfeature-provider-python/issues/8)) ([2b4523a](https://github.com/Dynatrace/openfeature-provider-python/commit/2b4523a713b74cd4ebf5f155baf7b5097037567e))
* rename lint-single-commit CI job to lint-commit-message ([#10](https://github.com/Dynatrace/openfeature-provider-python/issues/10)) ([7c58ef6](https://github.com/Dynatrace/openfeature-provider-python/commit/7c58ef6e73e69b46769af2c46e354dafea842ae5))
