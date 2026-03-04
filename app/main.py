from fastapi import FastAPI

from app.database import Base, engine
from app.models import (
    Ticket,  # noqa: F401 — import requis pour enregistrer la table dans Base.metadata
)
from app.redoc_docs import get_redoc_html_inline
from app.routers import tickets

# Create all tables in the database
Base.metadata.create_all(bind=engine)

# Create the FastAPI app
app = FastAPI(
    title="Ticket Management System",
    description="A simple REST API for managing support tickets",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,  # route ReDoc personnalisée (voir app/redoc_docs.py, contournement Docker)
)


@app.get("/redoc", include_in_schema=False)
async def redoc_html():
    """Doc ReDoc avec schéma OpenAPI en inline (évite page blanche sous Docker)."""
    return get_redoc_html_inline(app)

app.include_router(tickets.router)

@app.get("/", tags=["health"], summary="Health check")
def root():
    return {"status": "ok", "message": "Ticket API is running."}
