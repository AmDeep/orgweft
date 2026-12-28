import json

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
