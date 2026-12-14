"""FastAPI application entrypoint."""

from fastapi import FastAPI

from .database import Base, engine
from .routers import auth, categories, summary, transactions

Base.metadata.create_all(bind=engine)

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


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
