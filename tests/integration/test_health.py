from fastapi.testclient import TestClient

from backend.app.main import app


def test_health_v1_and_v2():
    client = TestClient(app)
    resp_v1 = client.get('/api/v1/health')
    resp_v2 = client.get('/api/v2/health')
    assert resp_v1.status_code == 200
    assert resp_v2.status_code == 200
    assert resp_v1.json()['status'] == 'success'
