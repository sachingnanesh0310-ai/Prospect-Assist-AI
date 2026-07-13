import json
from pathlib import Path
from typing import List

from fastapi import APIRouter, HTTPException

from app.models import CustomerProfile, ProspectRecommendation
from app.scoring import score_customer

router = APIRouter(prefix="/prospects", tags=["prospects"])

SAMPLE_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_customers.json"


def _load_sample_customers() -> List[CustomerProfile]:
    with open(SAMPLE_DATA_PATH, "r") as f:
        raw = json.load(f)
    return [CustomerProfile(**item) for item in raw]


@router.get("/", response_model=List[ProspectRecommendation])
def list_ranked_prospects():
    """
    Return every sample customer scored and ranked by overall priority,
    highest-priority prospect first. This powers the RM's daily worklist.
    """
    customers = _load_sample_customers()
    ranked = [score_customer(c) for c in customers]
    ranked.sort(key=lambda r: r.overall_priority, reverse=True)
    return ranked


@router.get("/{customer_id}", response_model=ProspectRecommendation)
def get_prospect_recommendation(customer_id: str):
    """Return the scored recommendation for a single customer by ID."""
    customers = _load_sample_customers()
    match = next((c for c in customers if c.customer_id == customer_id), None)
    if match is None:
        raise HTTPException(status_code=404, detail=f"No customer found with id {customer_id}")
    return score_customer(match)


@router.post("/score", response_model=ProspectRecommendation)
def score_arbitrary_customer(profile: CustomerProfile):
    """
    Score a customer profile passed directly in the request body.
    This is the endpoint a live data pipeline would call in production,
    feeding in real transaction/UPI/MSME signals per customer.
    """
    return score_customer(profile)
