import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from app.main import app
from app.database.mongodb import db_client

@pytest.fixture
def mock_mongodb():
    # Save original attributes to prevent test pollution
    orig_connect = db_client.connect
    orig_close = db_client.close
    orig_collection = db_client.logs_collection

    db_client.connect = MagicMock()
    db_client.close = MagicMock()
    mock_coll = MagicMock()
    db_client.logs_collection = mock_coll
    
    yield mock_coll

    # Restore original attributes
    db_client.connect = orig_connect
    db_client.close = orig_close
    db_client.logs_collection = orig_collection

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
