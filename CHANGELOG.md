# Changelog

All notable changes to this package are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

<!-- Version badges for PyPI are left out of the README on purpose: add one once the first release is published, because it shows "not found" until then. -->

## [Unreleased]

## [1.1.2] - 2026-11-29

### Changed
- Published on PyPI as `vardic-uk-business-check`.

## [1.1.1] - 2026-11-29

### Added

- Unit tests with mocked HTTP for every public method, error mapping and webhook verification, plus an optional live smoke test against the sandbox (set `VARDIC_TEST_KEY`).
- GitHub Actions: CI on Python 3.9 to 3.13, and a publish workflow for releases.
- Runnable examples in `examples/`.
- SECURITY.md, CONTRIBUTING.md, issue templates and Dependabot for actions.

### Changed

- `__version__` now matches the package version.
- Package description, keywords, project URLs and doc comments now describe what the API does today (VAT validation is not open yet).
- README: clearer examples and setup.
- Package metadata: classifiers for Python 3.9 to 3.13, project URLs, keywords, typed package marker and a fuller source distribution.

### Fixed

- HTTP error responses are now closed after the error body is read.

## [1.1.0] - 2026-11-29

- First public release.

[Unreleased]: https://github.com/vardic-dev/uk-business-check-python/compare/v1.1.1...HEAD
[1.1.1]: https://github.com/vardic-dev/uk-business-check-python/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/vardic-dev/uk-business-check-python/releases/tag/v1.1.0
