# SafeWork – Etap 4: FR-01 … FR-06

Implementacja funkcjonalności zgłaszania incydentu:
- FR-01 (RF-001): utworzenie nowego zgłoszenia
- FR-02 (RF-002): wybór typu problemu z listy kategorii
- FR-03 (RF-003): opis tekstowy
- FR-04 (RF-004): załączenie zdjęcia (JPEG/PNG/WEBP, max 5 MB, walidacja po sygnaturze pliku)
- FR-05 (RF-005): wskazanie miejsca zdarzenia
- FR-06 (RF-006): poziom pilności (niski / średni / wysoki / krytyczny)

## Uruchomienie

Wymagany Python 3.10+.

    python -m venv .venv
    # Windows:
    .venv\Scripts\activate
    # Linux/macOS:
    source .venv/bin/activate

    pip install -r requirements.txt
    uvicorn app.main:app --reload

Następnie otwórz w przeglądarce: http://localhost:8000

- Formularz zgłoszenia i lista zgłoszeń: http://localhost:8000
- Interaktywna dokumentacja API (Swagger): http://localhost:8000/docs

Dane są zapisywane do pliku `safework.db` (SQLite) oraz katalogu `uploads/` – oba tworzą się automatycznie.

## Testy

    pytest -v

Testy używają własnej, tymczasowej bazy i katalogu uploadów (zmienne środowiskowe `SAFWORK_DB`, `SAFWORK_UPLOADS`) – nie ruszają danych z deva.

## Struktura

    safework/
    ├── requirements.txt
    ├── README.md
    ├── app/
    │   ├── __init__.py
    │   ├── config.py          # ścieżki (baza, uploady) – konfigurowalne env-em
    │   ├── db.py              # połączenie SQLite + schemat
    │   ├── main.py            # aplikacja FastAPI, montaż routerów i plików
    │   ├── routers/
    │   │   ├── __init__.py
    │   │   └── incidents.py   # moduł Zgłoszeń (FR-01..FR-06)
    │   └── storage/
    │       ├── __init__.py
    │       └── photos.py      # zapis zdjęć + walidacja sygnatur
    ├── static/
    │   └── index.html         # UI (formularz + lista zgłoszeń)
    └── tests/
        └── test_incidents.py

