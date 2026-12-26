# Put the OrgWeft starter on GitHub

The starter is arranged as a standard Python source repository. The GitHub repository is not created automatically by generating this archive.

## 1. Create an empty repository

Create `orgweft` under the intended GitHub owner. Do not initialize it with an extra README, license or `.gitignore`, because those files are already included here. If you use a different owner or repository name, update the repository URLs in `pyproject.toml`, `CITATION.cff`, the README and release workflow before publishing.

## 2. Unpack and push

Unzip the source archive, open a terminal in the extracted project root and run:

```bash
git init
git add .
git commit -m "Initialize OrgWeft Python package"
git branch -M main
git remote add origin https://github.com/AmDeep/orgweft.git
git push -u origin main
```

If the repository is not `AmDeep/orgweft`, replace the remote URL.

## 3. Run checks locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev,shacl,api]"
pytest
ruff check .
python -m build
```

## 4. Start development from the backlog

Use `ROADMAP.md` and `ORGWEFT_GITHUB_ROADMAP.md` as the initial issue backlog. Create GitHub labels from the roadmap, then create issues in dependency order. The first priority is the canonical data contracts and standards profile before expanding extraction or connectors.

## 5. Do not publish immediately

The starter is version `0.1.0` and is marked Alpha. Run the benchmark and security milestones before making stability or superiority claims. Check whether the PyPI distribution name `orgweft` is available; a package name is not reserved simply because it appears in `pyproject.toml`. Configure PyPI Trusted Publishing only after the final owner, repository, workflow and environment names are known. See [RELEASING.md](RELEASING.md).
