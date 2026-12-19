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
$ brew install libmagic openjpeg # on macOS
$ sudo apt-get install libmagic1 libopenjp2-tools # on Debian or Ubuntu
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

Tests marked `openjpeg` are skipped unless `opj_decompress` is on `PATH`. Tests marked `kakadu` are skipped unless `KDU_EXPAND` is the path to `kdu_expand`, with `KDU_LIB` set to its library directory if it needs one. The [Kakadu demo binaries](https://kakadusoftware.com/documentation-downloads/downloads/) work for this; they are not included in this repository:

```bash
$ KDU_EXPAND=/path/to/kdu_expand KDU_LIB=/path/to/lib pdm run test
```

CI installs OpenJPEG but not Kakadu, so the Kakadu tests are skipped there.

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

JPEG2000 support is provided using [OpenJpeg](http://www.openjpeg.org/) by default. This results in considerably worse performance than Kakadu, but clearer licensing terms. Please review the [Kakadu Downloadable Executables Copyright and Disclaimer](https://github.com/jpstroop/loris-redux/blob/master/LICENSE#L75) and the [licensing terms for OpenJPEG](https://github.com/jpstroop/loris-redux/blob/master/LICENSE#L33). To configure Kakadu, [acquire and install the Kakadu binaries](http://kakadusoftware.com/), and replace the OpenJpeg transcoder configuration in the application config with:

```yaml
transcoders:
 # ....
  - class: loris.transcoders.kakadu_jp2_transcoder.KakaduJp2Transcoder
    bin: /absolute/path/to/kdu_expand
    lib: /absolute/path/to/THE_DIRECTORY_THAT_CONTAINS_libkdu_vXX.so
    src_format: jp2
```

Both JPEG2000 transcoders take the same settings:

- `bin` is the path to the decoder executable. When it is `null`, Loris looks for `opj_decompress` or `kdu_expand` on `PATH`.
- `lib` is a directory set as `LD_LIBRARY_PATH` and `DYLD_LIBRARY_PATH` when the decoder runs, or `null` for none.

The server won't start if `bin` is not an executable or `lib` is not a directory. If `bin` is `null` and the decoder isn't on `PATH`, the server starts and logs a warning, and JPEG2000 image requests fail with a 500 error.

## Style

Formatting and linting use [ruff](https://docs.astral.sh/ruff/), configured in [`pyproject.toml`](pyproject.toml):

```bash
$ pdm run ruff format .
$ pdm run ruff check --fix .
```
