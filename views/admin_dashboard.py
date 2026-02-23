"""
Admin Dashboard Page — Inventory Overview + Low Stock Alerts
"""

import streamlit as st
from sheets import get_inventory, get_low_stock_items, get_transactions
import pandas as pd


def render(user_role):
    if user_role != "admin":
        st.error("Access denied. Admin only.")
        return

    st.markdown("## Dashboard")

    if st.button("Refresh Data"):
        st.cache_resource.clear()
        st.rerun()

    inventory = get_inventory()
    low_stock = get_low_stock_items()

    # ── Summary Cards ──────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(label="Total Items", value=len(inventory))

    with col2:
        low_label = f"Low Stock ({len(low_stock)} items)" if len(low_stock) > 0 else "Low Stock"
        st.metric(
            label=low_label,
            value=len(low_stock),
        )

    with col3:
        categories = inventory["category"].nunique() if not inventory.empty else 0
        st.metric(label="Categories", value=categories)

    st.divider()

    # ── Low Stock Alerts ───────────────────────────────────────────
    st.markdown("### Low Stock Alerts")

    if low_stock.empty:
        st.success("All items are above reorder level.")
    else:
        st.warning(f"**{len(low_stock)} item(s)** need restocking!")

        # Display as a clean table instead of multi-column layout (better on mobile)
        alert_df = low_stock[["item_name", "current_stock", "unit", "reorder_level", "supplier_name", "supplier_contact"]].copy()
        alert_df.columns = ["Item", "Stock", "Unit", "Min", "Supplier", "Contact"]
        st.dataframe(alert_df, use_container_width=True, hide_index=True)

    st.divider()

    # ── Inventory Overview ─────────────────────────────────────────
    st.markdown("### Inventory Overview")

    if inventory.empty:
        st.info("No items in inventory yet.")
    else:
        display_df = inventory.copy()
        display_df["status"] = display_df.apply(
            lambda row: "LOW" if row["current_stock"] <= row["reorder_level"] else "OK",
            axis=1
        )

        st.dataframe(
            display_df[["item_name", "category", "current_stock", "unit", "reorder_level", "status", "supplier_name"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "item_name": st.column_config.TextColumn("Item", width="medium"),
                "category": st.column_config.TextColumn("Category", width="small"),
                "current_stock": st.column_config.NumberColumn("Stock", width="small"),
                "unit": st.column_config.TextColumn("Unit", width="small"),
                "reorder_level": st.column_config.NumberColumn("Min", width="small"),
                "status": st.column_config.TextColumn("Status", width="small"),
                "supplier_name": st.column_config.TextColumn("Supplier", width="small"),
            }
        )

    # ── Stock by Category Chart ────────────────────────────────────
    if not inventory.empty:
        st.divider()
        st.markdown("### Stock by Category")
        chart_data = inventory.groupby("category")["current_stock"].sum().reset_index()
        chart_data.columns = ["Category", "Total Stock"]
        st.bar_chart(chart_data, x="Category", y="Total Stock")

    # ── Recent Transactions ────────────────────────────────────────
    st.divider()
    st.markdown("### Recent Transactions")
    transactions = get_transactions(limit=10)
    if transactions.empty:
        st.info("No transactions yet.")
    else:
        st.dataframe(transactions, use_container_width=True, hide_index=True)
