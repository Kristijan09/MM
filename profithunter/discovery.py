"""Transform stored products into a ranked opportunity table."""

from __future__ import annotations

import pandas as pd

from profithunter.calculator import calculate_profit
from profithunter.scoring import score_opportunity


def build_opportunity_frame(products: pd.DataFrame) -> pd.DataFrame:
    """Add unit economics and transparent score columns without inventing inputs."""
    if products.empty:
        result = products.copy()
        for column in ("net_profit", "net_margin_pct", "break_even_price", "estimated_monthly_revenue", "estimated_monthly_profit", "opportunity_score", "score_explanation"):
            result[column] = pd.Series(dtype="object")
        return result

    rows = []
    for raw_product in products.to_dict(orient="records"):
        product = {key: (None if pd.isna(value) else value) for key, value in raw_product.items()}
        economics = calculate_profit(
            product.get("selling_price"), product.get("supplier_price"),
            product.get("transaction_fee_rate"), product.get("processing_fee_rate"),
            product.get("shipping_cost"), product.get("ad_cost"), product.get("tax_rate"),
        )
        score, explanation = score_opportunity(product, economics["net_margin_pct"])
        units = product.get("estimated_monthly_units")
        monthly_profit = economics["net_profit"] * float(units) if units is not None and economics["net_profit"] is not None else None
        monthly_revenue = float(product["selling_price"]) * float(units) if units is not None and product.get("selling_price") is not None else None
        rows.append({
            **product,
            **economics,
            "estimated_monthly_revenue": monthly_revenue,
            "estimated_monthly_profit": monthly_profit,
            "opportunity_score": score,
            "score_explanation": explanation,
        })
    return pd.DataFrame(rows)