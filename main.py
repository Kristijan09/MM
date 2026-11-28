"""Streamlit entry point for the ProfitHunter AI MVP."""

from __future__ import annotations

from io import StringIO

import pandas as pd
import plotly.express as px
import streamlit as st

from profithunter.calculator import calculate_profit
from profithunter.database import Database
from profithunter.discovery import build_opportunity_frame
from profithunter.ingestion import import_products_csv, product_template_csv
from profithunter.marketplaces import BUSINESS_MODELS, MARKETPLACES
from profithunter.reporting import export_excel, export_csv


st.set_page_config(page_title="ProfitHunter AI", page_icon="📈", layout="wide")
st.title("ProfitHunter AI")
st.caption("Evidence-led product research and unit economics. No fabricated demand or sales data.")

database = Database()
database.initialize()


def _rerun() -> None:
    st.rerun()


def _download_template() -> None:
    st.download_button(
        "Download CSV template",
        data=product_template_csv(),
        file_name="profithunter_products_template.csv",
        mime="text/csv",
    )


def _optional_float(value: str) -> float | None:
    return float(value.strip()) if value.strip() else None


page = st.sidebar.radio("Workspace", ["Dashboard", "Add product", "Import data", "Platforms & models"])
st.sidebar.info("Use official API exports or supplier/marketplace data you are permitted to use. Fees, taxes, and scores are configurable inputs.")

if page == "Dashboard":
    products = database.list_products()
    if products.empty:
        st.info("Your database is empty. Add a product manually or import a CSV with sourced observations to get started.")
        _download_template()
    else:
        opportunities = build_opportunity_frame(products)
        ranked = opportunities[opportunities["opportunity_score"].notna()].sort_values("opportunity_score", ascending=False)
        st.caption("All product metrics come from your inputs. Monthly sales and tax are estimates only when you provide assumptions.")
        metric_columns = st.columns(5)
        metric_columns[0].metric("Products tracked", len(products))
        metric_columns[1].metric("Scored opportunities", len(ranked))
        metric_columns[2].metric("Median net margin", f"{opportunities['net_margin_pct'].median():.1f}%" if opportunities["net_margin_pct"].notna().any() else "—")
        monthly_revenue = opportunities["estimated_monthly_revenue"].sum(min_count=1)
        monthly_profit = opportunities["estimated_monthly_profit"].sum(min_count=1)
        metric_columns[3].metric("Estimated monthly revenue", f"${monthly_revenue:,.2f}" if pd.notna(monthly_revenue) else "—")
        metric_columns[4].metric("Estimated monthly profit", f"${monthly_profit:,.2f}" if pd.notna(monthly_profit) else "—")

        top_tab, margin_tab, trend_tab, prices_tab = st.tabs(["Top 50", "Profit margins", "Fast-growing", "Price history"])
        display_columns = [
            "sku", "title", "category", "marketplace", "selling_price", "net_profit", "net_margin_pct",
            "estimated_monthly_revenue", "estimated_monthly_profit", "opportunity_score", "score_explanation", "source_label", "source_url", "observed_at",
        ]
        with top_tab:
            if ranked.empty:
                st.warning("No products have complete demand, competition, trend, sourcing, and accessibility scores. Add evidence-based ratings to rank them.")
            else:
                st.dataframe(ranked.head(50)[display_columns], use_container_width=True, hide_index=True)
                st.download_button("Export top 50 as CSV", export_csv(ranked.head(50)), "top_50_opportunities.csv", "text/csv")
        with margin_tab:
            profitable = opportunities.sort_values("net_margin_pct", ascending=False, na_position="last").head(50)
            st.dataframe(profitable[display_columns], use_container_width=True, hide_index=True)
        with trend_tab:
            trend = opportunities[opportunities["trend_score"].notna()].sort_values("trend_score", ascending=False).head(50)
            if trend.empty:
                st.info("No trend ratings have been entered. Use a dated, attributable trend observation; no trend is inferred from sample data.")
            else:
                st.dataframe(trend[display_columns], use_container_width=True, hide_index=True)
        with prices_tab:
            history = database.price_history()
            if history.empty:
                st.info("No price observations yet. Import a dated price update to create a history chart.")
            else:
                selected = st.selectbox("Product", sorted(history["sku"].unique()))
                series = history[history["sku"] == selected].melt(
                    id_vars=["captured_at", "sku"], value_vars=["supplier_price", "selling_price"],
                    var_name="price_type", value_name="price",
                ).dropna(subset=["price"])
                if not series.empty:
                    st.plotly_chart(px.line(series, x="captured_at", y="price", color="price_type", markers=True, title=f"Price history: {selected}"), use_container_width=True)
                st.dataframe(history[history["sku"] == selected], use_container_width=True, hide_index=True)

        st.download_button("Export all products as CSV", export_csv(opportunities), "profithunter_report.csv", "text/csv")
        st.download_button(
            "Export products and price history as Excel",
            data=export_excel(opportunities, database.price_history()),
            file_name="profithunter_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

elif page == "Add product":
    st.subheader("Add a product")
    st.caption("Use evidence-backed ratings from 0–100. Leave a rating blank when you do not have evidence.")
    with st.form("product_form"):
        left, right = st.columns(2)
        with left:
            sku = st.text_input("SKU / unique ID *")
            title = st.text_input("Product name *")
            category = st.selectbox("Category", ["Electronics and accessories", "Home and kitchen", "Fitness and sports", "Beauty and personal care", "Pet products", "Automotive accessories", "Fashion accessories", "Digital products", "Other"])
            marketplace = st.selectbox("Target marketplace", list(MARKETPLACES))
            supplier = st.text_input("Supplier name")
            supplier_url = st.text_input("Supplier product URL")
            marketplace_url = st.text_input("Marketplace / competitor URL")
            inventory_model = st.selectbox("Fulfilment model", ["Dropshipping", "Print-on-demand", "Affiliate", "Digital", "Inventory", "Other"])
        with right:
            supplier_price = st.text_input("Supplier cost per sale (USD; blank = unknown)")
            selling_price = st.text_input("Expected selling price (USD; blank = unknown)")
            transaction_fee_rate = st.text_input("Marketplace transaction fee (%; blank = unknown)")
            processing_fee_rate = st.text_input("Payment processing fee (%; blank = unknown)")
            shipping_cost = st.text_input("Shipping / fulfilment cost per sale (USD; blank = unknown)")
            ad_cost = st.text_input("Advertising cost per sale (USD; blank = unknown)")
            tax_rate = st.text_input("Tax reserve (% of sale; blank = unknown, estimate only)")
            monthly_units = st.number_input("Estimated monthly units (your assumption; 0 = unknown)", min_value=0, step=1)
        st.markdown("**Opportunity inputs (0–100)**")
        score_columns = st.columns(5)
        score_columns[0].markdown("Demand 25 pts")
        demand_score = score_columns[0].text_input("Demand rating (blank = unknown)", key="demand")
        score_columns[1].markdown("Competition 15 pts")
        competition_score = score_columns[1].text_input("Competition level (blank = unknown)", key="competition", help="Enter crowdedness 0–100; 100 means very crowded and is inverted in scoring.")
        score_columns[2].markdown("Trend growth 15 pts")
        trend_score = score_columns[2].text_input("Trend rating (blank = unknown)", key="trend")
        score_columns[3].markdown("Sourcing 10 pts")
        sourcing_score = score_columns[3].text_input("Sourcing simplicity (blank = unknown)", key="sourcing")
        score_columns[4].markdown("Access 10 pts")
        accessibility_score = score_columns[4].text_input("Seller accessibility (blank = unknown)", key="access", help="Account for eligibility from North Macedonia, payout, and onboarding after verification.")
        source_label = st.text_input("Evidence source / observation label")
        source_url = st.text_input("Evidence URL")
        observed_at = st.text_input("Evidence observation date (ISO date or datetime)")
        notes = st.text_area("Evidence notes and assumptions")
        submitted = st.form_submit_button("Save product")
    if submitted:
        if not sku.strip() or not title.strip():
            st.error("SKU and product name are required.")
        else:
            try:
                scores = {
                    "demand_score": demand_score, "competition_score": competition_score, "trend_score": trend_score,
                    "sourcing_score": sourcing_score, "accessibility_score": accessibility_score,
                }
                parsed_scores = {key: (int(value) if value.strip() else None) for key, value in scores.items()}
                row = {
                    "sku": sku.strip(), "title": title.strip(), "category": category, "marketplace": marketplace,
                    "supplier": supplier, "supplier_url": supplier_url, "marketplace_url": marketplace_url,
                    "inventory_model": inventory_model, "supplier_price": _optional_float(supplier_price),
                    "selling_price": _optional_float(selling_price),
                    "transaction_fee_rate": (fee / 100 if (fee := _optional_float(transaction_fee_rate)) is not None else None),
                    "processing_fee_rate": (fee / 100 if (fee := _optional_float(processing_fee_rate)) is not None else None),
                    "shipping_cost": _optional_float(shipping_cost), "ad_cost": _optional_float(ad_cost),
                    "tax_rate": (rate / 100 if (rate := _optional_float(tax_rate)) is not None else None),
                    "estimated_monthly_units": monthly_units or None, **parsed_scores,
                    "source_label": source_label, "source_url": source_url, "observed_at": observed_at, "notes": notes,
                }
                database.upsert_products([row])
                st.success("Product saved.")
                _rerun()
            except ValueError as exc:
                st.error(f"Check numeric inputs, ratings, and evidence date: {exc}")

elif page == "Import data":
    st.subheader("Import data")
    st.write("Import a CSV containing products and their sourced observations. Existing SKUs are updated; leave unsupported or unknown values blank.")
    _download_template()
    uploaded = st.file_uploader("Product CSV", type=["csv"])
    if uploaded is not None and st.button("Import products"):
        try:
            count = import_products_csv(database, StringIO(uploaded.getvalue().decode("utf-8-sig")))
            st.success(f"Imported or updated {count} product rows.")
        except (ValueError, UnicodeDecodeError) as exc:
            st.error(str(exc))
    st.divider()
    st.write("Price updates create timestamped price-history observations. CSV columns: `sku`, `captured_at` (ISO date/time), `supplier_price`, `selling_price`, `source_label`, `source_url`.")
    price_file = st.file_uploader("Dated price-update CSV", type=["csv"], key="price_csv")
    if price_file is not None and st.button("Import price updates"):
        try:
            count = database.import_price_updates(StringIO(price_file.getvalue().decode("utf-8-sig")))
            st.success(f"Recorded {count} dated price observations.")
        except (ValueError, UnicodeDecodeError) as exc:
            st.error(str(exc))

elif page == "Platforms & models":
    st.subheader("Marketplace comparison")
    st.warning("Platform eligibility, fee schedules, payout methods, traffic, and rules change. Verify current official terms and North Macedonia seller eligibility before investing; this MVP does not claim live platform data.")
    market_df = pd.DataFrame(MARKETPLACES.values())
    st.dataframe(market_df, use_container_width=True, hide_index=True)
    st.subheader("Business model trade-offs")
    st.dataframe(pd.DataFrame(BUSINESS_MODELS), use_container_width=True, hide_index=True)
    st.info("Low-logistics starting point: compare digital products, affiliate publishing, and print-on-demand. Choose only after confirming platform/country eligibility and validating demand from attributable observations. Dropshipping avoids holding stock but still requires supplier reliability, returns, delivery, and customer-service work.")
    st.subheader("Unit economics preview")
    test_price = st.number_input("Selling price (USD)", min_value=0.0, value=25.0)
    test_cost = st.number_input("Supplier cost (USD)", min_value=0.0, value=8.0)
    test_result = calculate_profit(test_price, test_cost, 0.12, 0.03, 4.0, 2.0, 0.0)
    st.write(f"Example only, using the assumptions shown: net profit **${test_result['net_profit']:.2f}**, net margin **{test_result['net_margin_pct']:.1f}%**, break-even price **${test_result['break_even_price']:.2f}**. Replace all assumptions with verified rates.")
