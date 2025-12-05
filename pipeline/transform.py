from pathlib import Path
from datetime import datetime

import pandas as pd

# We’ll use a fixed reference date for metrics like tenure / active-at-date
REF_DATE = pd.Timestamp("2025-12-31")


# -------------------------------
# CORE TRANSFORM FUNCTIONS
# -------------------------------

def clean_customers(customers: pd.DataFrame) -> pd.DataFrame:
    """
    Basic cleaning & enrichment for the customers table.
    """
    df = customers.copy()

    # Ensure correct types
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")

    # Normalize text fields
    df["country"] = df["country"].astype(str).str.strip()
    df["segment"] = df["segment"].astype(str).str.strip()

    # Tenure and signup month for cohort-style analysis
    df["tenure_days"] = (REF_DATE - df["signup_date"]).dt.days
    df["signup_month"] = df["signup_date"].dt.to_period("M").astype(str)

    return df


def enrich_subscriptions(
    subscriptions: pd.DataFrame,
    customers_clean: pd.DataFrame,
    plans: pd.DataFrame,
) -> pd.DataFrame:
    """
    Enrich subscriptions with customer + plan info
    and compute basic MRR-style metrics.
    """
    subs = subscriptions.copy()

    # Date handling
    subs["start_date"] = pd.to_datetime(subs["start_date"], errors="coerce")
    subs["end_date"] = pd.to_datetime(subs["end_date"], errors="coerce")
    subs["is_active"] = subs["is_active"].astype(bool)

    # Join with customers (country, segment)
    subs = subs.merge(
        customers_clean[["customer_id", "country", "segment", "signup_date"]],
        on="customer_id",
        how="left",
    )

    # Join with plans
    subs = subs.merge(
        plans[["plan_id", "plan_name", "monthly_price", "billing_cycle"]],
        on="plan_id",
        how="left",
    )

    # Monthly recurring revenue (MRR) equivalent
    def _monthly_mrr(row):
        price = row["monthly_price"]
        if pd.isna(price):
            return None
        if row["billing_cycle"] == "annual":
            return price / 12.0
        return price

    subs["monthly_mrr"] = subs.apply(_monthly_mrr, axis=1)

    # Active at reference date? (for “current MRR”)
    subs["active_at_ref"] = (
        (subs["start_date"] <= REF_DATE)
        & (subs["end_date"].isna() | (subs["end_date"] >= REF_DATE))
    )

    return subs


def enrich_usage(
    usage_events: pd.DataFrame,
    subscriptions_enriched: pd.DataFrame,
    plans: pd.DataFrame,
) -> pd.DataFrame:
    """
    Enrich usage events with subscription + plan context.
    """
    usage = usage_events.copy()

    usage["event_date"] = pd.to_datetime(usage["event_date"], errors="coerce")
    usage["event_month"] = usage["event_date"].dt.to_period("M").astype(str)

    # Attach subscription -> customer/plan context
    usage = usage.merge(
        subscriptions_enriched[["subscription_id", "customer_id", "plan_id"]],
        on="subscription_id",
        how="left",
    )

    usage = usage.merge(
        plans[["plan_id", "plan_name"]],
        on="plan_id",
        how="left",
    )

    return usage


# -------------------------------
# ANALYTIC AGGREGATIONS
# -------------------------------

def build_aggregates(
    customers_clean: pd.DataFrame,
    subscriptions_enriched: pd.DataFrame,
    usage_enriched: pd.DataFrame,
) -> dict:
    """
    Build several analytic tables a DE / analytics team would care about.
    """

    # 1) Active customers by country
    active_by_country = (
        customers_clean[customers_clean["is_active"]]
        .groupby("country")["customer_id"]
        .nunique()
        .reset_index(name="active_customers")
        .sort_values("active_customers", ascending=False)
    )

    # 2) Current MRR by plan (using active_at_ref)
    current_mrr_by_plan = (
        subscriptions_enriched[subscriptions_enriched["active_at_ref"]]
        .groupby("plan_name")["monthly_mrr"]
        .sum()
        .reset_index(name="current_mrr")
        .sort_values("current_mrr", ascending=False)
    )

    # 3) Feature usage by month & plan
    feature_usage_by_month_plan = (
        usage_enriched
        .groupby(["event_month", "plan_name", "feature_name"])["quantity"]
        .sum()
        .reset_index()
        .sort_values(["event_month", "plan_name", "feature_name"])
    )

    return {
        "active_customers_by_country": active_by_country,
        "current_mrr_by_plan": current_mrr_by_plan,
        "feature_usage_by_month_plan": feature_usage_by_month_plan,
    }


def transform_all(raw_data: dict) -> dict:
    """
    Orchestrate the full transform step.

    raw_data is expected to come from extract_all_from_api() and contain:
      - customers
      - plans
      - subscriptions
      - usage_events
    """
    customers = raw_data["customers"]
    plans = raw_data["plans"]
    subscriptions = raw_data["subscriptions"]
    usage_events = raw_data["usage_events"]

    customers_clean = clean_customers(customers)
    subscriptions_enriched = enrich_subscriptions(subscriptions, customers_clean, plans)
    usage_enriched = enrich_usage(usage_events, subscriptions_enriched, plans)

    aggregates = build_aggregates(
        customers_clean=customers_clean,
        subscriptions_enriched=subscriptions_enriched,
        usage_enriched=usage_enriched,
    )

    # Return both the cleaned/enriched base tables AND the aggregates
    return {
        "customers_clean": customers_clean,
        "subscriptions_enriched": subscriptions_enriched,
        "usage_enriched": usage_enriched,
        **aggregates,
    }


# -------------------------------
# DEBUG / LOCAL TESTING
# -------------------------------

if __name__ == "__main__":
    # This block lets you run `python pipeline/transform.py`
    # and see everything end-to-end using the extract step.

    from extract import (
        ApiConfig,
        MockSaaSApiClient,
        extract_all_from_api,
    )

    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data"

    print(f"📂 Using data directory: {data_dir}")

    config = ApiConfig(base_url="https://api.mock-saas.local", api_key=None)
    api_client = MockSaaSApiClient(config=config, data_dir=data_dir)

    # 1) Extract
    raw = extract_all_from_api(api_client)

    # 2) Transform
    transformed = transform_all(raw)

    print("✅ Transform step completed.")
    for name, df in transformed.items():
        if isinstance(df, pd.DataFrame):
            print(f" - {name}: {df.shape[0]} rows x {df.shape[1]} columns")
