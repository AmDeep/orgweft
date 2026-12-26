import pytest

from orgweft import SQLiteStore


@pytest.fixture
def store():
    db = SQLiteStore(":memory:")
    yield db
    db.close()
