"""API tests: machines, readings, predictions, alerts and dashboard."""
import numpy as np

from ml.synthetic import MachineSimulator

API = "/api/v1"


def _create_machine(client, name="TEST-01", machine_type="Air Compressor"):
    r = client.post(f"{API}/machines", json={"name": name, "machine_type": machine_type, "location": "Lab"})
    assert r.status_code == 201, r.text
    return r.json()


def test_health(client):
    body = client.get(f"{API}/health").json()
    assert body["status"] == "ok"
    assert body["model_loaded"] is True


def test_machine_crud(client):
    m = _create_machine(client)
    assert m["status"] == "unknown"
    assert client.post(f"{API}/machines", json={"name": "TEST-01", "machine_type": "Air Compressor"}).status_code == 409
    assert client.post(f"{API}/machines", json={"name": "X", "machine_type": "Toaster"}).status_code == 422
    r = client.patch(f"{API}/machines/{m['id']}", json={"location": "Hall C"})
    assert r.json()["location"] == "Hall C"
    assert len(client.get(f"{API}/machines").json()) == 1
    assert client.delete(f"{API}/machines/{m['id']}").status_code == 204
    assert client.get(f"{API}/machines/{m['id']}").status_code == 404


def test_ingest_readings_creates_predictions_and_alert(client):
    m = _create_machine(client)
    sim = MachineSimulator("Air Compressor", np.random.default_rng(5), failure_rate=0)
    sim.start_degradation("overheating", duration=60, progress=0.8)
    for _ in range(8):
        values, _, _ = sim.step()
        r = client.post(f"{API}/sensors/readings", json={"machine_id": m["id"], **values})
        assert r.status_code == 201, r.text
        assert r.json()["prediction"] is not None

    readings = client.get(f"{API}/sensors/readings/{m['id']}").json()
    assert len(readings) == 8
    history = client.get(f"{API}/predictions/machines/{m['id']}").json()
    assert len(history) == 8

    machine = client.get(f"{API}/machines/{m['id']}").json()
    assert machine["status"] in ("warning", "critical")
    assert machine["latest_failure_type"] == "overheating"

    alerts = client.get(f"{API}/alerts", params={"status": "open"}).json()
    assert len(alerts) == 1  # deduplicated: one active alert per machine
    alert = alerts[0]
    assert alert["machine_name"] == "TEST-01"

    r = client.patch(f"{API}/alerts/{alert['id']}", json={"status": "resolved"})
    assert r.json()["status"] == "resolved" and r.json()["resolved_at"] is not None


def test_adhoc_prediction(client):
    payload = {"temperature": 60, "vibration": 2.4, "pressure": 5.5, "voltage": 400,
               "rotational_speed": 1750, "machine_type": "Centrifugal Pump"}
    r = client.post(f"{API}/predictions/predict", json=payload)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["risk_level"] in ("healthy", "warning", "critical")
    assert body["recommendation"]

    del payload["machine_type"]
    assert client.post(f"{API}/predictions/predict", json=payload).status_code == 422


def test_run_prediction_without_readings_is_404(client):
    m = _create_machine(client)
    assert client.post(f"{API}/predictions/machines/{m['id']}/run").status_code == 404


def test_dashboard_summary(client):
    _create_machine(client)
    body = client.get(f"{API}/dashboard/summary").json()
    assert body["total_machines"] == 1
    assert body["status_counts"]["unknown"] == 1
