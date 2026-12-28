# Releasing OrgWeft

## Before the first public release

1. Confirm that the `orgweft` project name is available on PyPI or choose a new distribution name. The Python import package may remain `orgweft` if the distribution name changes.
2. Create or verify the GitHub repository and update repository URLs in `pyproject.toml`, README, `CITATION.cff` and workflows.
3. Create the PyPI project or configure a PyPI pending publisher for the exact GitHub owner/repository.
4. Configure a Trusted Publisher on PyPI with repository owner `AmDeep`, repository `orgweft`, workflow filename `publish.yml`, and environment name `pypi`. These values must match the actual repository and workflow.
5. Enable the `pypi` GitHub environment. Add required reviewers if desired. Do not create a long-lived PyPI API token for this workflow.
6. Run the full CI suite and review the wheel and source distribution contents.

## Release a version

1. Update `version` in `pyproject.toml` and `__version__` in `src/orgweft/__init__.py`.
2. Update `CHANGELOG.md` and `CITATION.cff`.
3. Run:

   ```bash
   python -m pip install -e ".[dev,shacl,api]"
   pytest
   ruff check .
   python -m build
   python -m twine check dist/*
   ```

4. Commit and push the release change.
5. Create and push a matching tag, for example `v0.1.0`.
6. Confirm that the publishing workflow completed and that the PyPI release can be installed in a clean environment.

The TestPyPI workflow also installs the exact uploaded version from TestPyPI, without resolving
the package itself from production PyPI, and checks its import version in an isolated environment.

The publishing workflow uses OIDC Trusted Publishing. PyPI's configured publisher must match the repository, workflow file and environment exactly.
