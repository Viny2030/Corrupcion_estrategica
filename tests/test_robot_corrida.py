"""Cada corrida del robot queda registrada; sin corridas, la frescura da alarma."""
import os
import tempfile

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "t.db").replace("\\", "/")
os.environ["ROBOT_TOKEN"] = "prueba"

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402


def estado(cliente):
    datos = cliente.get("/api/frescura").json()["datos"]
    return next(d for d in datos if d["id"] == "novedades")["estado"]


def test_corrida_registrada():
    with TestClient(app) as cliente:
        assert estado(cliente) == "atrasado_tecnico"
        assert cliente.post("/api/robot/corrida", json={"hallazgos": 0}).status_code == 401
        r = cliente.post("/api/robot/corrida", json={"hallazgos": 0}, headers={"X-Robot-Token": "prueba"})
        assert r.status_code == 201
        assert estado(cliente) == "al_dia"
