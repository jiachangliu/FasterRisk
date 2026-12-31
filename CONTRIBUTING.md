# Contributing

Contributions are welcome, and they are greatly appreciated! Every little bit
helps, and credit will always be given.

## Types of Contributions

### Report Bugs

If you are reporting a bug, please include:

* Your operating system name and version.
* Any details about your local setup that might be helpful in troubleshooting.
* Detailed steps to reproduce the bug.

### Fix Bugs

Look through the GitHub issues for bugs. Anything tagged with "bug" and "help
wanted" is open to whoever wants to implement it.

### Implement Features

Look through the GitHub issues for features. Anything tagged with "enhancement"
and "help wanted" is open to whoever wants to implement it.

### Write Documentation

You can never have enough documentation! Please feel free to contribute to any
part of the documentation, such as the official docs, docstrings, or even
on the web in blog posts, articles, and such.

### Submit Feedback

If you are proposing a feature:

* Explain in detail how it would work.
* Keep the scope as narrow as possible, to make it easier to implement.
* Remember that this is a volunteer-driven project, and that contributions
  are welcome :)

## Get Started!

Ready to contribute? Here's how to set up `fasterrisk` for local development.

1. Download a copy of `fasterrisk` locally.
2. Use Python 3.11 or later and Poetry 2.2 or later. For the Jupyter
   tools, use Python 3.11.5 or later. Install the locked dependencies and
   the local package.

    ```console
    $ poetry install
    ```

3. Use `git` (or similar) to create a branch for local development and make your changes:

    ```console
    $ git checkout -b name-of-your-bugfix-or-feature
    ```

4. When you're done making changes, check that your changes conform to any code formatting requirements and pass any tests.

5. Commit your changes and open a pull request.

## Run the tests

After installing the project, run these commands from the repository root.

```sh
poetry run python tests/download_test_data.py
poetry run python -m pytest
```

The first command downloads the Adult training and test splits, PIMA, and
FICO from Google Drive into `tests/`. It converts FICO to comma-separated
values with `RiskPerformance` first and checks the SHA-256 of each CSV.
Rerunning it skips verified files and replaces a mismatched file only after
verifying the download. Git ignores all four CSVs.

To run the score card and missing-value tests without downloading any data,
use `poetry run python -m pytest tests/test_score_visual.py tests/test_binarizer_missing.py`.

The [Test FasterRisk workflow](https://github.com/interpretml/FasterRisk/actions/workflows/tests.yml)
runs on pushes to `main`, on pull requests, and on manual runs. It builds one
wheel and tests it in fresh environments on Linux, macOS, and Windows with
Python 3.11 through 3.14. Each job downloads and verifies its own test data.
The workflow treats warnings as errors and requires at least 25 passing
tests with no skips.

## Build the documentation

The documentation uses a separate Python 3.13 environment. From the repository
root, run the following commands to build the HTML pages using the saved
notebook outputs.

```sh
python3.13 -m venv build/docs-venv
build/docs-venv/bin/python -m pip install -r docs/requirements.txt
build/docs-venv/bin/python -m sphinx -b html docs docs/_build/html
```

## Publish a release

The [Publish FasterRisk workflow](https://github.com/interpretml/FasterRisk/actions/workflows/publish.yml)
runs manually from `main`. Use the commit containing the final version and
metadata. Each run calls the same workflow as regular testing. It builds
the source archive and wheel once, checks both with Twine, and tests the
installed wheel in all 12 environments. Both publishing jobs require these
checks to succeed. The selected job uploads the same files that passed
verification.

1. Run `check` to build and test the files without publishing.
2. Run `testpypi` and verify the release on
   [TestPyPI](https://test.pypi.org/project/fasterrisk/).
3. Run `pypi` from the same revision. The workflow checks the SHA-256 of
   each file against that version on TestPyPI before requesting a review
   in the GitHub `pypi` environment. Review the commit and files before
   allowing the upload.

Both indexes use [Trusted Publishing](https://docs.pypi.org/trusted-publishers/).
The GitHub publisher on each project uses owner `interpretml`, repository
`FasterRisk` and workflow filename `publish.yml`. Set the environment to
`testpypi` on TestPyPI and `pypi` on PyPI. No API tokens are needed.

## Pull Request Guidelines

Before you submit a pull request, check that it meets these guidelines:

1. The pull request should include additional tests if appropriate.
2. If the pull request adds functionality, the docs should be updated.
3. The pull request should work for all currently supported operating systems and versions of Python.

## Code of Conduct

Please note that the `fasterrisk` project is released with a
Code of Conduct. By contributing to this project you agree to abide by its terms.
