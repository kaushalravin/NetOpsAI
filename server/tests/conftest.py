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
    orig_logs = db_client.logs_collection
    orig_diag = db_client.diagnosis_collection

    db_client.connect = MagicMock()
    db_client.close = MagicMock()
    mock_logs_coll = MagicMock()
    mock_diag_coll = MagicMock()

    # Sensible mock defaults
    mock_logs_coll.count_documents.return_value = 0
    mock_logs_coll.find.return_value.sort.return_value.skip.return_value.limit.return_value = []
    mock_logs_coll.distinct.return_value = []
    mock_logs_coll.aggregate.return_value = []
    mock_logs_coll.find_one.return_value = None

    mock_diag_coll.count_documents.return_value = 0
    mock_diag_coll.find.return_value.sort.return_value.limit.return_value = []
    mock_diag_coll.find_one.return_value = None

    db_client.logs_collection = mock_logs_coll
    db_client.diagnosis_collection = mock_diag_coll
    
    yield mock_logs_coll

    # Restore original attributes
    db_client.connect = orig_connect
    db_client.close = orig_close
    db_client.logs_collection = orig_logs
    db_client.diagnosis_collection = orig_diag

@pytest.fixture
def mock_db(mock_mongodb):
    return mock_mongodb

@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c
