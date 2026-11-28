"""Transparent per-sale unit economics."""

from __future__ import annotations

from math import isfinite


def calculate_profit(
    selling_price: float | None,
    supplier_price: float | None,
    transaction_fee_rate: float | None = 0.0,
    processing_fee_rate: float | None = 0.0,
    shipping_cost: float | None = 0.0,
    ad_cost: float | None = 0.0,
    tax_rate: float | None = 0.0,
) -> dict[str, float | None]:
    """Return estimated fees, profit, margin, and break-even price.

    Rates are fractions of the selling price, e.g. ``0.12`` means 12%.
    Taxes are a user-entered reserve estimate, not tax advice or a tax calculation.
    """
    values = (selling_price, supplier_price, transaction_fee_rate, processing_fee_rate, shipping_cost, ad_cost, tax_rate)
    if any(value is None for value in values):
        return {
            "transaction_fee": None,
            "processing_fee": None,
            "tax_reserve": None,
            "total_cost": None,
            "net_profit": None,
            "net_margin_pct": None,
            "break_even_price": None,
        }
    normalized = [float(value) for value in values]
    if not all(isfinite(value) for value in normalized):
        raise ValueError("All costs, prices, and rates must be finite numbers.")
    price, supplier, transaction_rate, processing_rate, shipping, advertising, taxes = normalized
    if min(price, supplier, transaction_rate, processing_rate, shipping, advertising, taxes) < 0:
        raise ValueError("Prices, costs, and rates cannot be negative.")
    if any(rate > 1 for rate in (transaction_rate, processing_rate, taxes)):
        raise ValueError("Fee and tax rates must be fractions between 0 and 1.")

    transaction_fee = price * transaction_rate
    processing_fee = price * processing_rate
    tax_reserve = price * taxes
    net_profit = price - transaction_fee - processing_fee - tax_reserve - supplier - shipping - advertising
    denominator = 1 - transaction_rate - processing_rate - taxes
    break_even = (supplier + shipping + advertising) / denominator if denominator > 0 else None
    return {
        "transaction_fee": transaction_fee,
        "processing_fee": processing_fee,
        "tax_reserve": tax_reserve,
        "total_cost": supplier + shipping + advertising + transaction_fee + processing_fee + tax_reserve,
        "net_profit": net_profit,
        "net_margin_pct": net_profit / price * 100 if price > 0 else None,
        "break_even_price": break_even,
    }