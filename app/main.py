"""FastAPI application entrypoint."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from .database import Base, engine
from .routers import auth, categories, summary, transactions

Base.metadata.create_all(bind=engine)

DASHBOARD_HTML_PATH = Path(__file__).resolve().parent / "templates" / "dashboard.html"

app = FastAPI(
    title="Personal Finance Tracker",
    description="JWT-authenticated personal finance API with transactions, "
    "categories and monthly summaries.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(summary.router)


@app.get("/", include_in_schema=False)
def dashboard() -> HTMLResponse:
    """개인 자산·가계부 웹 대시보드 (순수 HTML/CSS/SVG/JS, 외부 CDN 없음)."""
    return HTMLResponse(DASHBOARD_HTML_PATH.read_text(encoding="utf-8"))


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
