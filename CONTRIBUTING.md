# Contributing

Thanks for helping. Bug reports and small, focused pull requests are welcome.

## Set up

You need Python 3.9 or newer. There are no dependencies to install.

```sh
python -m unittest discover -s tests -t . -v
```

Tests use the standard library `unittest` with mocked HTTP, so they need no network or API key. To also run the live smoke test against the sandbox, set `VARDIC_TEST_KEY` to a `vd_test_` key:

```sh
VARDIC_TEST_KEY=vd_test_... python -m unittest discover -s tests -t . -v
```

## Pull requests

- Keep the package free of runtime dependencies (standard library only).
- Add or update a test for every change in behaviour.
- Update the README when you change the public API.
- Add a line under "Unreleased" in `CHANGELOG.md`.

Questions about the API itself: hello@vardic.dev. Security problems: see `SECURITY.md`.
