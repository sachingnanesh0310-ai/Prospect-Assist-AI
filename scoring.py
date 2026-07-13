"""
Prospect Assist AI — scoring engine.

This module turns raw transaction / UPI / MSME signals into ranked,
explainable product recommendations for an RM to act on.

The scoring here is a transparent, rule-weighted engine so every score
can be justified to a compliance reviewer. A trained model (e.g. a
gradient-boosted ranker) can be dropped in behind the same
`score_customer()` interface without changing the API contract.
"""

from app.models import CustomerProfile, ProductRecommendation, ProspectRecommendation


def _score_working_capital_loan(profile: CustomerProfile) -> ProductRecommendation | None:
    msme = profile.msme_signal
    txn = profile.transaction_signal

    if not msme.is_registered_msme:
        return None

    score = 0.0
    reasons = []

    if msme.working_capital_gap_signal:
        score += 40
        reasons.append("cash-flow pattern suggests a working-capital gap")
    if txn.high_value_txn_count_90d >= 3:
        score += 25
        reasons.append("frequent high-value transactions in the last 90 days")
    if msme.gst_turnover_band in ("5-10 Cr", "10-25 Cr"):
        score += 20
        reasons.append(f"GST turnover band ({msme.gst_turnover_band}) fits current lending criteria")
    if profile.upi_signal.merchant_payment_ratio > 0.4:
        score += 15
        reasons.append("high share of merchant UPI inflows indicates active trade volume")

    if score == 0:
        return None

    return ProductRecommendation(
        product="MSME Working Capital Loan",
        reason="; ".join(reasons),
        talking_points=[
            "Ask about upcoming inventory or receivables cycles that need bridging.",
            "Mention pre-approved limit based on GST turnover, subject to underwriting.",
            "Highlight faster disbursal vs. their current working-capital source, if known.",
        ],
        priority_score=min(score, 100),
        compliance_notes=[
            "Any indicative limit is illustrative only and subject to full credit underwriting.",
            "Do not quote a specific interest rate without confirming current published rates.",
        ],
    )


def _score_salary_account_upgrade(profile: CustomerProfile) -> ProductRecommendation | None:
    txn = profile.transaction_signal
    if not txn.salary_credit_detected:
        return None

    score = 0.0
    reasons = []

    if txn.avg_monthly_credit > 75000:
        score += 35
        reasons.append("monthly salary credit exceeds premium account threshold")
    if txn.avg_monthly_debit / max(txn.avg_monthly_credit, 1) < 0.6:
        score += 20
        reasons.append("healthy surplus between monthly credits and debits")
    if profile.upi_signal.monthly_upi_txn_count > 40:
        score += 15
        reasons.append("high UPI activity suggests appetite for a rewards-linked account")

    if score == 0:
        return None

    return ProductRecommendation(
        product="Premium Salary Account + Rewards Card",
        reason="; ".join(reasons),
        talking_points=[
            "Lead with fee waivers and rewards relevant to their spending pattern.",
            "Mention zero-balance benefits carrying over from their current salary account.",
        ],
        priority_score=min(score, 100),
        compliance_notes=[
            "Confirm current eligibility criteria before quoting a specific account variant.",
        ],
    )


def _score_upi_merchant_solutions(profile: CustomerProfile) -> ProductRecommendation | None:
    upi = profile.upi_signal
    if upi.merchant_payment_ratio < 0.3:
        return None

    score = 0.0
    reasons = []

    if upi.monthly_upi_volume > 200000:
        score += 30
        reasons.append("high monthly UPI merchant volume")
    if upi.merchant_payment_ratio > 0.6:
        score += 25
        reasons.append("majority of UPI activity is merchant-linked, suggesting a business use case")

    if score == 0:
        return None

    return ProductRecommendation(
        product="UPI QR / Merchant Payment Solutions",
        reason="; ".join(reasons),
        talking_points=[
            "Ask if they currently run a side business or storefront accepting UPI payments.",
            "Position a merchant QR + settlement account bundle for simpler reconciliation.",
        ],
        priority_score=min(score, 100),
        compliance_notes=[
            "Verify business/KYC documentation requirements before onboarding as a merchant.",
        ],
    )


SCORERS = [
    _score_working_capital_loan,
    _score_salary_account_upgrade,
    _score_upi_merchant_solutions,
]


def _opening_line(profile: CustomerProfile, top: ProductRecommendation) -> str:
    return (
        f"Hi {profile.name.split()[0]}, based on your recent activity I noticed "
        f"{top.reason.split(';')[0].strip()} — thought it might be worth a quick chat "
        f"about our {top.product}."
    )


def score_customer(profile: CustomerProfile) -> ProspectRecommendation:
    """Run all scorers against a customer profile and rank the resulting products."""
    recommendations = [r for r in (scorer(profile) for scorer in SCORERS) if r is not None]
    recommendations.sort(key=lambda r: r.priority_score, reverse=True)

    overall_priority = recommendations[0].priority_score if recommendations else 0.0
    opening_line = (
        _opening_line(profile, recommendations[0])
        if recommendations
        else f"Hi {profile.name.split()[0]}, checking in to see how your account is serving you."
    )

    return ProspectRecommendation(
        customer_id=profile.customer_id,
        name=profile.name,
        overall_priority=overall_priority,
        recommended_products=recommendations,
        suggested_opening_line=opening_line,
    )
