"""Regression checks for the published package metadata."""

from __future__ import annotations

import re
from importlib.metadata import distribution

import orgweft


def _requirement_name(requirement: str) -> str:
    match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9_.-]*)", requirement)
    assert match is not None, f"unrecognized Requires-Dist entry: {requirement}"
    return match.group(1).lower().replace("_", "-")


def _extra_name(requirement: str) -> str | None:
    _, separator, marker = requirement.partition(";")
    if not separator:
        return None
    match = re.search(r"""extra\s*==\s*['"]([^'"]+)['"]""", marker)
    return match.group(1) if match else None


def test_installed_package_version_matches_wheel_metadata() -> None:
    package = distribution("orgweft")

    assert package.version == orgweft.__version__


def test_runtime_dependencies_are_limited_to_core_packages() -> None:
    package = distribution("orgweft")
    runtime_requirements = {
        _requirement_name(requirement)
        for requirement in package.requires or []
        if _extra_name(requirement) is None
    }

    assert runtime_requirements == {"pydantic", "rdflib"}


def test_optional_capabilities_stay_in_their_declared_extras() -> None:
    package = distribution("orgweft")
    requirements_by_extra: dict[str, set[str]] = {}
    for requirement in package.requires or []:
        extra = _extra_name(requirement)
        if extra is not None:
            requirements_by_extra.setdefault(extra, set()).add(_requirement_name(requirement))

    assert {"pyshacl"} <= requirements_by_extra["shacl"]
    assert {"fastapi", "uvicorn"} <= requirements_by_extra["api"]
    assert {"pyshacl", "fastapi", "uvicorn"} <= requirements_by_extra["all"]
    assert {
        "build",
        "httpx",
        "httpx2",
        "pytest",
        "pytest-cov",
        "ruff",
        "mypy",
        "twine",
    } <= requirements_by_extra["dev"]


def test_distribution_exposes_expected_command_line_entry_points() -> None:
    entry_points = {
        entry_point.name: entry_point.value
        for entry_point in distribution("orgweft").entry_points
    }

    assert entry_points["orgweft"] == "orgweft.cli:main"
    assert entry_points["orgweft-api"] == "orgweft.api:main"
