from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import BASE_DIR, UPLOAD_DIR
from .db import init_db
from .routers import incidents

# Inicjalizacja przy imporcie: działa też pod TestClientem bez wyzwalania lifespan.
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
init_db()

app = FastAPI(title="SafeWork", version="0.4.0", description="Etap 4: FR-01..FR-06")

app.include_router(incidents.router)
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(Path(BASE_DIR, "static", "index.html"))

