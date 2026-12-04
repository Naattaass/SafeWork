from datetime import datetime

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from ..config import UPLOAD_DIR
from ..db import get_conn
from ..storage.photos import PhotoValidationError, save_photo

router = APIRouter(prefix="/api/incidents", tags=["incidents"])

# FR-02: zdefiniowane kategorie (value ↔ etykieta dla UI)
INCIDENT_TYPES = {
    "awaria-maszyny": "Awaria maszyny / urządzenia",
    "sytuacja-niebezpieczna": "Sytuacja niebezpieczna",
    "wypadek": "Wypadek / kontuzja",
    "usterka": "Usterka techniczna",
    "warunki-pracy": "Warunki pracy / porządek",
    "inne": "Inne",
}

# FR-06: poziomy pilności (wartości ASCII w bazie; etykiety z polskimi znakami w UI)
URGENCIES = ("niski", "sredni", "wysoki", "krytyczny")

MAX_DESCRIPTION_LEN = 2000
MAX_LOCATION_LEN = 200
MAX_REPORTER_LEN = 100
MAX_PHOTO_BYTES = 5 * 1024 * 1024  # 5 MB


def _to_dict(row) -> dict:
    d = dict(row)
    d["photo_url"] = f"/uploads/{d['photo_path']}" if d["photo_path"] else None
    return d


@router.post("", status_code=201, summary="FR-01: Utwórz zgłoszenie")
async def create_incident(
    incident_type: str = Form(..., alias="type"),
    description: str = Form(...),
    location: str = Form(...),
    urgency: str = Form(...),
    reporter: str = Form(""),
    photo: UploadFile | None = File(default=None),
):
    # --- walidacja pól wymaganych (spójna z AC-US-001) ---
    if incident_type not in INCIDENT_TYPES:
        raise HTTPException(400, f"Nieznany typ zgłoszenia: {incident_type!r}")

    description = description.strip()
    if not description:
        raise HTTPException(400, "Opis nie może być pusty.")
    if len(description) > MAX_DESCRIPTION_LEN:
        raise HTTPException(400, f"Opis przekracza {MAX_DESCRIPTION_LEN} znaków.")

    location = location.strip()
    if not location:
        raise HTTPException(400, "Miejsce zdarzenia nie może być puste.")
    if len(location) > MAX_LOCATION_LEN:
        raise HTTPException(400, f"Miejsce przekracza {MAX_LOCATION_LEN} znaków.")

    if urgency not in URGENCIES:
        raise HTTPException(400, f"Pilność musi być jedną z: {', '.join(URGENCIES)}.")

    reporter = reporter.strip()
    if len(reporter) > MAX_REPORTER_LEN:
        raise HTTPException(400, f"Pole zgłaszający przekracza {MAX_REPORTER_LEN} znaków.")

    # --- FR-04: opcjonalne zdjęcie, czytane partiami z limitem rozmiaru ---
    photo_name = None
    if photo is not None and photo.filename:
        chunks: list[bytes] = []
        size = 0
        while True:
            chunk = await photo.read(1024 * 1024)
            if not chunk:
                break
            size += len(chunk)
            if size > MAX_PHOTO_BYTES:
                raise HTTPException(413, "Zdjęcie przekracza limit 5 MB.")
            chunks.append(chunk)
        try:
            photo_name = save_photo(b"".join(chunks), UPLOAD_DIR)
        except PhotoValidationError as exc:
            raise HTTPException(exc.status_code, exc.detail) from exc

    # --- zapis (sync, docelowo < 2 s; RNF-WY-001) ---
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO incidents (ticket_no, type, description, location, urgency,"
            " photo_path, status, reporter, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, 'nowe', ?, datetime('now'))",
            ("", incident_type, description, location, urgency, photo_name, reporter),
        )
        incident_id = cur.lastrowid
        ticket_no = f"SW-{datetime.now():%Y%m%d}-{incident_id:05d}"
        conn.execute(
            "UPDATE incidents SET ticket_no = ? WHERE id = ?", (ticket_no, incident_id)
        )
        conn.commit()
        row = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()
    finally:
        conn.close()

    return _to_dict(row)


@router.get("", summary="Lista zgłoszeń (do testów i listy w UI)")
def list_incidents(limit: int = 50):
    limit = max(1, min(limit, 200))
    conn = get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM incidents ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    finally:
        conn.close()
    return [_to_dict(r) for r in rows]


@router.get("/meta", summary="Słowniki: typy i pilność")
def meta():
    return {
        "types": [{"value": k, "label": v} for k, v in INCIDENT_TYPES.items()],
        "urgencies": list(URGENCIES),
    }


@router.get("/{incident_id}", summary="Szczegóły zgłoszenia")
def get_incident(incident_id: int):
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM incidents WHERE id = ?", (incident_id,)
        ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(404, "Nie znaleziono zgłoszenia.")
    return _to_dict(row)

