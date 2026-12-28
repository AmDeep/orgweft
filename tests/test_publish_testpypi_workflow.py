from pathlib import Path
import re


WORKFLOW_PATH = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "publish-testpypi.yml"
)
WORKFLOW = WORKFLOW_PATH.read_text()


def _job_block(job_name: str) -> str:
    lines = WORKFLOW.splitlines()
    jobs_start = lines.index("jobs:")
    start = next(
        index
        for index in range(jobs_start + 1, len(lines))
        if lines[index] == f"  {job_name}:"
    )
    end = next(
        (
            index
            for index in range(start + 1, len(lines))
            if re.match(r"^  [A-Za-z_][A-Za-z0-9_-]*:\s*$", lines[index])
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])


def test_testpypi_workflow_remains_manual_and_builds_checked_distributions():
    build = _job_block("build")

    assert "on:\n  workflow_dispatch:" in WORKFLOW
    assert "python -m build" in build
    assert "python -m twine check dist/*" in build
    assert "actions/upload-artifact@v4" in build
    assert "testpypi-distributions" in build
    assert "package_version: ${{ steps.read_version.outputs.package_version }}" in build
    assert "tomllib.load(open('pyproject.toml', 'rb'))['project']['version']" in build
    assert '"package_version=$PACKAGE_VERSION" >> "$GITHUB_OUTPUT"' in build
    assert "id-token: write" not in build


def test_only_publish_job_has_oidc_and_does_not_execute_package_code():
    publish = _job_block("publish")
    verify = _job_block("verify")

    assert WORKFLOW.count("id-token: write") == 1
    assert "id-token: write" in publish
    assert "id-token" not in verify
    assert "environment:" in publish
    assert "name: testpypi" in publish
    assert "repository-url: https://test.pypi.org/legacy/" in publish

    for forbidden in (
        "actions/checkout@",
        "actions/setup-python@",
        "pip install",
        "import orgweft",
        "orgweft --help",
    ):
        assert forbidden not in publish


def test_verification_waits_for_publish_without_oidc_and_checks_testpypi_install():
    verify = _job_block("verify")

    assert "needs: [build, publish]" in verify
    assert "permissions: {}" in verify
    assert "actions/download-artifact@v4" in verify
    assert "name: testpypi-distributions" in verify
    assert "working-directory: /tmp" in verify
    assert "PACKAGE_VERSION: ${{ needs.build.outputs.package_version }}" in verify
    assert "--index-url https://pypi.org/simple" in verify
    assert '"pydantic>=2.7,<3" "rdflib>=7.0,<8"' in verify
    assert "--index-url https://test.pypi.org/simple/" in verify
    assert '--no-deps "orgweft==${PACKAGE_VERSION}"' in verify
    assert "for attempt in {1..6}" in verify
    assert "orgweft.__version__" in verify
    assert "/tmp/orgweft-testpypi/bin/orgweft --help" in verify
