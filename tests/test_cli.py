import json
import pytest

from orgweft.cli import main


def test_ontology_validate_cli_reports_valid_rdf_and_triple_count(tmp_path, capsys):
    ontology_file = tmp_path / "pilot.ttl"
    ontology_file.write_text(
        "@prefix ex: <https://example.org/> .\nex:alice ex:name \"Alice\" .\n",
        encoding="utf-8",
    )

    result = main(["ontology-validate", str(ontology_file), "--format", "turtle"])

    assert result == 0
    assert json.loads(capsys.readouterr().out) == {"valid_rdf": True, "triple_count": 1}


import pytest


def test_cli_help_lists_commands_without_initializing_database(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])

    assert exc_info.value.code == 0
    output = capsys.readouterr().out
    assert "OrgWeft knowledge infrastructure CLI" in output
    for command in ("init", "ingest", "stats", "context", "ontology-validate"):
        assert command in output
    assert not (tmp_path / ".orgweft").exists()
