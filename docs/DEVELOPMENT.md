# Development

Create a virtual environment and install the project and development extras:

```bash
python -m pip install -e ".[dev,shacl,api]"
python -m pytest
ruff check .
mypy src/orgweft
python -m build
python -m twine check dist/*
```

Add focused tests for behavior changes. Keep optional integrations optional and avoid adding mandatory
provider or database dependencies to the core package.
