"""
Staff Transactions Page — Stock In / Stock Out
"""

import streamlit as st
from sheets import get_inventory, update_stock, get_transactions


def render(user_role):
    st.markdown("## Stock In / Stock Out")
    st.caption("Log inventory changes when stock arrives or you open new supplies.")

    st.divider()

    # Load inventory
    inventory = get_inventory()
    if inventory.empty:
        st.warning("No items in inventory. Ask an admin to add items first.")
        return

    # Build item options
    item_options = {
        f"{row['item_name']}  ({row['current_stock']} {row['unit']})": row["item_id"]
        for _, row in inventory.iterrows()
    }

    # Item selector
    selected_label = st.selectbox(
        "Select Item",
        options=list(item_options.keys()),
        help="Choose the item you want to add or remove stock for"
    )
    selected_id = item_options[selected_label]

    # Quantity + Notes
    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
    notes = st.text_input("Notes (optional)", placeholder="e.g., Opened for morning batch")

    st.markdown("")

    # Action buttons
    col_in, col_out = st.columns(2)

    with col_in:
        stock_in = st.button(
            "+ Stock In",
            use_container_width=True,
            type="primary",
            help="New stock arrived from supplier"
        )

    with col_out:
        stock_out = st.button(
            "- Stock Out",
            use_container_width=True,
            help="Opened/used stock for production"
        )

    # Process actions
    if stock_in:
        try:
            new_stock = update_stock(selected_id, quantity, notes or "Stock In")
            st.success(f"Added **{quantity}** — New stock: **{new_stock}**")
            st.cache_resource.clear()
            st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")

    if stock_out:
        try:
            new_stock = update_stock(selected_id, -quantity, notes or "Stock Out")
            st.success(f"Removed **{quantity}** — New stock: **{new_stock}**")
            st.cache_resource.clear()
            st.rerun()
        except Exception as e:
            st.error(f"Error: {e}")

    # Recent transactions
    st.divider()
    st.markdown("### Recent Transactions")

    transactions = get_transactions(limit=20)
    if transactions.empty:
        st.info("No transactions yet.")
    else:
        st.dataframe(
            transactions,
            use_container_width=True,
            hide_index=True,
            column_config={
                "timestamp": st.column_config.TextColumn("Time", width="medium"),
                "item_name": st.column_config.TextColumn("Item", width="medium"),
                "change": st.column_config.TextColumn("Change", width="small"),
                "notes": st.column_config.TextColumn("Notes", width="large"),
            }
        )
