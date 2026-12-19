# loris-redux

[![CI](https://github.com/jpstroop/loris-redux/actions/workflows/ci.yml/badge.svg?branch=master)](https://github.com/jpstroop/loris-redux/actions/workflows/ci.yml) [![Maintainability](https://api.codeclimate.com/v1/badges/ffde55935b8967cd546a/maintainability)](https://codeclimate.com/github/jpstroop/loris-redux/maintainability)
[![License: New BSD](https://img.shields.io/badge/license-New%20BSD-blue.svg)](https://github.com/jpstroop/loris-redux/blob/master/LICENSE)
[![Python 3.15](https://img.shields.io/badge/python-3.15-yellow.svg)](https://www.python.org/downloads/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A rewrite of loris using [CherryPy](http://cherrypy.org/) and Python 3.15.

## Running the Application and Tests

Not for Production! Also, this assumes you have [PDM](https://pdm-project.org/) installed. The Python version is pinned in [`.tool-versions`](.tool-versions).

Install the Application

```bash
$ brew install libmagic # on macOS only
$ pdm install
```

Run the Server in debug mode

```bash
$ pdm run python run.py
```

 * Info: `http://localhost:5004/loris:sample.jp2/info.json`
 * Pixels: `http://localhost:5004/loris:sample.jp2/full/800,/0/default.jpg`

There is also an extension service, `/resolvers.json` that lists the available resolvers. This is still WIP (see [#101](https://github.com/jpstroop/loris-redux/issues/101)), but the concept is there.

Run tests

```bash
$ pdm run test
```

If you want to see logging output while running the tests, run them with pytest:

```bash
$ pdm run pytest -s <optional/path/to/test/file.py>
```

You can also add `-v` to see the names of the tests being run. [Pytest has a lot of options](http://doc.pytest.org/en/latest/usage.html).

Every run checks branch coverage and fails below 97%. Add `--no-cov` when you run a single file.

To write an HTML coverage report to `cov_html/`:

```bash
$ pdm run pytest --cov-report html:cov_html
```

Run all the checks (ruff format, ruff lint, mypy strict and the tests), as CI does on Linux and macOS arm64:

```bash
$ pdm run gates
```

## IIIF Compliance

All [IIIF Image API 3.0 features](https://iiif.io/api/image/3.0/compliance/) are implemented. These can be enabled and disabled in [`loris/config.yaml`](loris/config.yaml). The server will set the compliance level accordingly, and raise exceptions/sent the appropriate HTTP error responses for the disabled features. Level 0 is always supported.

There is a non-standard option to support just tiles and scale factors at an otherwise level 0 compliance. This is enabled and configured in the `application` section of [`loris/config.yaml`](loris/config.yaml).

## JPEG2000 Support

Kakadu binaries [are included in this repository](https://github.com/jpstroop/loris-redux/tree/master/tests/kakadu) __for testing purposes__, however, JPEG2000 support is provided using [OpenJpeg](http://www.openjpeg.org/) by default. This results  considerably worse performance, but clearer licensing terms. Please review the [Kakadu Downloadable Executables Copyright and Disclaimer](https://github.com/jpstroop/loris-redux/blob/master/LICENSE#L75) and the [licensing terms for OpenJPEG](https://github.com/jpstroop/loris-redux/blob/master/LICENSE#L33). To configure Kakadu, [acquire and install the Kakadu binaries](http://kakadusoftware.com/), and replace the OpenJpeg transcoder configuration in the application config with:

```yaml
transcoders:
 # ....
  - class: loris.transcoders.kakadu_jp2_transcoder.KakaduJp2Transcoder
    bin: /absolute/path/to/kdu_expand
    lib: /absolute/path/to/THE_DIRECTORY_THAT_CONTAINS_libkdu_vXX.so
    src_format: jp2
```

The bundled OpenJPEG and Kakadu binaries cover Linux x86_64 and macOS i386 only. On other platforms, including macOS arm64, JPEG2000 image requests fail with a 500 error, and the tests that need the binaries are skipped.

## Style

Formatting and linting use [ruff](https://docs.astral.sh/ruff/), configured in [`pyproject.toml`](pyproject.toml):

```bash
$ pdm run ruff format .
$ pdm run ruff check --fix .
```
