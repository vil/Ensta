# Development setup

Ensta is a Python package. The project and CI currently target Python 3.10, so use Python 3.10 for the closest match. Dependencies and developer commands are managed with Pipenv.

## Create the environment

From the repository root, install Pipenv if needed, then create the virtual environment with Python 3.10 and install the locked dependencies:

```sh
python3.10 -m pip install --user pipenv
pipenv --python 3.10
pipenv install --dev
```

Activate it with `pipenv shell`, or prefix individual commands with `pipenv run`. No Instagram credentials are needed for the unit tests; they use local fixtures and a local HTTP server.

## Test and format

```sh
pipenv run test
pipenv run coverage
pipenv run format
pipenv run lint
```

`test` runs the unittest suite, `coverage` runs it and writes `coverage.xml`, `format` applies the repository's configured autopep8 formatting, and `lint` runs Ruff.

## Debug a test

Run a single test under Python's built-in debugger (`pdb`):

```sh
pipenv run python -m pdb -m unittest test_ensta.test_media_resolver.DownloadTest.test_404
```

To debug the full suite, replace the test path with `test_ensta`. Useful `pdb` commands include `n` (next), `s` (step), `c` (continue), `p expression` (print), and `q` (quit).

## Troubleshooting

- If Pipenv selects the wrong interpreter, remove the project environment with `pipenv --rm`, then run `pipenv --python 3.10` and `pipenv install --dev` again.
- If imports fail with `ModuleNotFoundError`, confirm commands are run through `pipenv run` (or from `pipenv shell`) and dependencies were installed successfully.
- The current tests are local unit tests. Features that make real Instagram requests may require credentials and should not be used as the default test path.
