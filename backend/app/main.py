import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import feasibility, auth, compare, simulate

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

app = FastAPI(
    title="Zoning & Federal Program Feasibility Co-Pilot",
    description="AI-powered housing regulatory and development feasibility intelligence",
    version="1.0.0",
)

origins = settings.CORS_ORIGINS.split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(feasibility.router, prefix="/api", tags=["feasibility"])
app.include_router(compare.router, prefix="/api", tags=["regulatory-intelligence"])
app.include_router(simulate.router, prefix="/api", tags=["regulatory-intelligence"])


@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
