from fastapi import FastAPI

from app.database import Base, engine
from app.routers import tickets
from app.models import Ticket
# Create all tables in the database
Base.metadata.create_all(bind=engine)

# Create the FastAPI app
app = FastAPI(
    title="Ticket Management System",
    description="A simple REST API for managing support tickets",
    version="0.1.0",
    docs_url="/docs"
)

app.include_router(tickets.router)

@app.get("/", tags=["health"], summary="Health check")
def root():
    return {"status": "ok", "message": "Ticket API is running."}
