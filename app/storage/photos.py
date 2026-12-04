import uuid
from pathlib import Path

ALLOWED_MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


class PhotoValidationError(Exception):
    """Błąd walidacji pliku – mapowany na odpowiedni kod HTTP w routerze."""

    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def sniff_mime(head: bytes) -> str | None:
    """Rozpoznaje rzeczywisty format pliku po pierwszych bajtach."""
    if head.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "image/webp"
    return None


def save_photo(data: bytes, upload_dir: Path) -> str:
    """Zapisuje zdjęcie pod losową, bezpieczną nazwą i zwraca nazwę pliku."""
    if not data:
        raise PhotoValidationError(400, "Plik zdjęcia jest pusty.")

    mime = sniff_mime(data[:12])
    if mime is None:
        raise PhotoValidationError(
            415,
            "Nieobsługiwany format zdjęcia (dozwolone: JPEG, PNG, WEBP).",
        )

    name = f"{uuid.uuid4().hex}{ALLOWED_MIME_TO_EXT[mime]}"
    (upload_dir / name).write_bytes(data)
    return name

