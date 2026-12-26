def test_api_factory_health(tmp_path):
    pytest = __import__("pytest")
    pytest.importorskip("fastapi")
    try:
        import httpx2  # noqa: F401
    except ImportError:
        pytest.importorskip("httpx")
    from fastapi.testclient import TestClient
    from orgweft.api import create_app

    app = create_app(str(tmp_path / "api.sqlite3"))
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
