"""
Pydantic data models for Prospect Assist AI.

These describe the shape of the financial signals we ingest per customer,
and the shape of the recommendation we hand back to an RM or digital channel.
"""

from typing import List, Optional
from pydantic import BaseModel, Field


class TransactionSignal(BaseModel):
    avg_monthly_credit: float = Field(..., description="Average monthly credit amount (INR)")
    avg_monthly_debit: float = Field(..., description="Average monthly debit amount (INR)")
    salary_credit_detected: bool = Field(False, description="Whether a recurring salary-like credit was detected")
    high_value_txn_count_90d: int = Field(0, description="Count of high-value transactions in the last 90 days")


class UPISignal(BaseModel):
    monthly_upi_txn_count: int = Field(0, description="Number of UPI transactions per month")
    monthly_upi_volume: float = Field(0, description="Total UPI transaction volume per month (INR)")
    merchant_payment_ratio: float = Field(0, description="Share of UPI volume going to merchant/business VPAs (0-1)")


class MSMESignal(BaseModel):
    is_registered_msme: bool = Field(False, description="Whether the customer is a registered MSME")
    udyam_category: Optional[str] = Field(None, description="Udyam classification: Micro / Small / Medium")
    gst_turnover_band: Optional[str] = Field(None, description="Approximate annual turnover band from GST filings")
    working_capital_gap_signal: bool = Field(False, description="Heuristic flag for a working-capital funding gap")


class CustomerProfile(BaseModel):
    customer_id: str
    name: str
    segment: Optional[str] = Field(None, description="e.g. Salaried, Self-Employed, MSME Owner")
    transaction_signal: TransactionSignal
    upi_signal: UPISignal
    msme_signal: MSMESignal


class ProductRecommendation(BaseModel):
    product: str
    reason: str
    talking_points: List[str]
    priority_score: float = Field(..., ge=0, le=100)
    compliance_notes: List[str] = Field(default_factory=list)


class ProspectRecommendation(BaseModel):
    customer_id: str
    name: str
    overall_priority: float = Field(..., ge=0, le=100)
    recommended_products: List[ProductRecommendation]
    suggested_opening_line: str
