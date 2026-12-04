import base64
import os
import tempfile

# Env ustawiamy PRZED importem aplikacji, aby testy używały tymczasowej bazy/uploadów.
_TMP = tempfile.mkdtemp(prefix="safework-test-")
os.environ["SAFWORK_DB"] = os.path.join(_TMP, "test.db")
os.environ["SAFWORK_UPLOADS"] = os.path.join(_TMP, "uploads")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)

PNG_1PX = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
)

BASE_FORM = {
    "type": "usterka",
    "description": "Kapiący zawór przy linii 2.",
    "location": "Hala A",
    "urgency": "sredni",
}


def test_fr01_create_minimal_without_photo():
    r = client.post("/api/incidents", data=BASE_FORM)
    assert r.status_code == 201
    body = r.json()
    assert body["ticket_no"].startswith("SW-")
    assert body["status"] == "nowe"
    assert body["photo_url"] is None


def test_fr04_photo_attached_and_served():
    r = client.post(
        "/api/incidents",
        data=BASE_FORM,
        files={"photo": ("k.png", PNG_1PX, "image/png")},
    )
    assert r.status_code == 201
    url = r.json()["photo_url"]
    assert url and url.startswith("/uploads/")
    assert client.get(url).status_code == 200


def test_missing_required_field_returns_422():
    form = dict(BASE_FORM)
    del form["location"]  # FR-05 pominięte
    assert client.post("/api/incidents", data=form).status_code == 422


def test_blank_description_rejected():
    form = dict(BASE_FORM, description="   ")
    assert client.post("/api/incidents", data=form).status_code == 400


def test_fr02_unknown_type_rejected():
    form = dict(BASE_FORM, type="cos-mego")
    assert client.post("/api/incidents", data=form).status_code == 400


def test_fr06_unknown_urgency_rejected():
    form = dict(BASE_FORM, urgency="pilne!!!")
    assert client.post("/api/incidents", data=form).status_code == 400


def test_disguised_photo_rejected_by_signature():
    files = {"photo": ("fake.png", b"<html>to nie jest obraz</html>", "image/png")}
    assert client.post("/api/incidents", data=BASE_FORM, files=files).status_code == 415


def test_oversized_photo_rejected():
    big = b"\xff\xd8\xff" + b"\x00" * (5 * 1024 * 1024 + 1)
    files = {"photo": ("big.jpg", big, "image/jpeg")}
    assert client.post("/api/incidents", data=BASE_FORM, files=files).status_code == 413


def test_list_contains_created_and_get_by_id_works():
    created = client.post("/api/incidents", data=BASE_FORM).json()
    lst = client.get("/api/incidents").json()
    assert any(i["ticket_no"] == created["ticket_no"] for i in lst)
    assert client.get(f"/api/incidents/{created['id']}").status_code == 200
    assert client.get("/api/incidents/999999").status_code == 404
