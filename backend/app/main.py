from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.api.routes.generate import router as generate_router
from app.api.routes.history import router as history_router
from app.api.routes.health import router as health_router
from app.core.config import settings
from app.db.session import Base, engine
from app.models import CheckRecord

app = FastAPI(title=settings.app_name)
frontend_dir = Path(__file__).resolve().parents[2] / "frontend"


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    ensure_check_columns()


def ensure_check_columns() -> None:
    inspector = inspect(engine)
    if "checks" not in inspector.get_table_names():
        return

    existing_columns = {column["name"] for column in inspector.get_columns("checks")}

    with engine.begin() as connection:
        if "category" not in existing_columns:
            connection.execute(text("ALTER TABLE checks ADD COLUMN category VARCHAR(128)"))
        if "reason" not in existing_columns:
            connection.execute(text("ALTER TABLE checks ADD COLUMN reason VARCHAR(255)"))
        if "provider" not in existing_columns:
            connection.execute(text("ALTER TABLE checks ADD COLUMN provider VARCHAR(32)"))
        if "model_name" not in existing_columns:
            connection.execute(
                text("ALTER TABLE checks ADD COLUMN model_name VARCHAR(128)")
            )


app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


@app.get("/", include_in_schema=False)
def read_index() -> FileResponse:
    return FileResponse(frontend_dir / "index.html")


app.include_router(health_router)
app.include_router(generate_router)
app.include_router(history_router)
