from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import prospects

app = FastAPI(
    title="Prospect Assist AI",
    description=(
        "An AI copilot for IDBI Bank RMs. Mines transaction, UPI, and MSME "
        "financial signals to surface who to approach, why, and what to say — "
        "turning buried data into ready-to-act, compliant sales conversations."
    ),
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(prospects.router)


@app.get("/")
def root():
    return {
        "service": "Prospect Assist AI",
        "status": "ok",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
