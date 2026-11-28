"""CSV and Excel report exports."""

from __future__ import annotations

from io import BytesIO

import pandas as pd


def export_csv(frame: pd.DataFrame) -> str:
    return frame.to_csv(index=False)


def export_excel(products: pd.DataFrame, price_history: pd.DataFrame) -> bytes:
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        products.to_excel(writer, sheet_name="Opportunities", index=False)
        price_history.to_excel(writer, sheet_name="Price history", index=False)
    return output.getvalue()