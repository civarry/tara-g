"""
Master List Page — Full CRUD for inventory items (Admin only)
"""

import streamlit as st
from sheets import get_inventory, add_item, delete_item, update_item


def render(user_role):
    if user_role != "admin":
        st.error("Access denied. Admin only.")
        return

    st.markdown("## Master List")
    st.caption("Manage all inventory items, categories, suppliers, and reorder levels.")

    if st.button("Refresh"):
        st.cache_resource.clear()
        st.rerun()

    inventory = get_inventory()

    # ── Add New Item ───────────────────────────────────────────────
    st.divider()
    st.markdown("### Add New Item")

    with st.form("add_item_form", clear_on_submit=True):
        new_name = st.text_input("Item Name *", placeholder="e.g., Matcha Powder")
        new_category = st.selectbox(
            "Category *",
            options=["Milk Tea Powder", "Syrup", "Toppings", "Packaging", "Creamer", "Other"],
        )
        col1, col2 = st.columns(2)
        with col1:
            new_stock = st.number_input("Initial Stock *", min_value=0, value=0, step=1)
            new_unit = st.selectbox("Unit *", options=["bags", "bottles", "packs", "pcs", "liters", "kg"])
        with col2:
            new_reorder = st.number_input("Reorder Level *", min_value=0, value=5, step=1)
            new_supplier = st.text_input("Supplier Name", placeholder="e.g., ABC Supplies")

        new_contact = st.text_input("Supplier Contact", placeholder="e.g., 09171234567")

        submitted = st.form_submit_button("Add Item", use_container_width=True, type="primary")

        if submitted:
            if not new_name.strip():
                st.error("Item name is required.")
            else:
                try:
                    item_id = add_item(
                        new_name.strip(), new_category, new_stock,
                        new_unit, new_reorder, new_supplier.strip(), new_contact.strip()
                    )
                    st.success(f"Added **{new_name}** (ID: {item_id})")
                    st.cache_resource.clear()
                    st.rerun()
                except Exception as e:
                    st.error(f"Error adding item: {e}")

    # ── Current Inventory ──────────────────────────────────────────
    st.divider()
    st.markdown("### Current Inventory")

    if inventory.empty:
        st.info("No items yet. Add your first item above!")
        return

    st.dataframe(
        inventory,
        use_container_width=True,
        hide_index=True,
        column_config={
            "item_id": st.column_config.NumberColumn("ID", width="small"),
            "item_name": st.column_config.TextColumn("Item", width="medium"),
            "category": st.column_config.TextColumn("Category", width="small"),
            "current_stock": st.column_config.NumberColumn("Stock", width="small"),
            "unit": st.column_config.TextColumn("Unit", width="small"),
            "reorder_level": st.column_config.NumberColumn("Min", width="small"),
            "supplier_name": st.column_config.TextColumn("Supplier", width="small"),
            "supplier_contact": st.column_config.TextColumn("Contact", width="small"),
        }
    )

    # ── Edit / Delete ──────────────────────────────────────────────
    st.divider()
    st.markdown("### Edit / Delete Item")

    item_options = {
        f"[{row['item_id']}] {row['item_name']}": row["item_id"]
        for _, row in inventory.iterrows()
    }

    selected_label = st.selectbox("Select item to edit/delete", list(item_options.keys()))
    selected_id = item_options[selected_label]
    selected_row = inventory[inventory["item_id"] == selected_id].iloc[0]

    with st.form("edit_item_form"):
        edit_name = st.text_input("Item Name", value=selected_row["item_name"])
        edit_category = st.selectbox(
            "Category",
            options=["Milk Tea Powder", "Syrup", "Toppings", "Packaging", "Creamer", "Other"],
            index=["Milk Tea Powder", "Syrup", "Toppings", "Packaging", "Creamer", "Other"].index(
                selected_row["category"]
            ) if selected_row["category"] in ["Milk Tea Powder", "Syrup", "Toppings", "Packaging", "Creamer", "Other"] else 5
        )

        col1, col2 = st.columns(2)
        with col1:
            edit_stock = st.number_input("Current Stock", min_value=0, value=int(selected_row["current_stock"]))
            edit_unit = st.selectbox(
                "Unit",
                options=["bags", "bottles", "packs", "pcs", "liters", "kg"],
                index=["bags", "bottles", "packs", "pcs", "liters", "kg"].index(
                    selected_row["unit"]
                ) if selected_row["unit"] in ["bags", "bottles", "packs", "pcs", "liters", "kg"] else 0
            )
        with col2:
            edit_reorder = st.number_input("Reorder Level", min_value=0, value=int(selected_row["reorder_level"]))
            edit_supplier = st.text_input("Supplier Name", value=selected_row["supplier_name"])

        edit_contact = st.text_input("Supplier Contact", value=str(selected_row["supplier_contact"]))

        col_save, col_delete = st.columns(2)

        with col_save:
            save = st.form_submit_button("Save Changes", use_container_width=True, type="primary")

        with col_delete:
            delete = st.form_submit_button("Delete Item", use_container_width=True)

        if save:
            try:
                update_item(
                    selected_id, edit_name.strip(), edit_category, edit_stock,
                    edit_unit, edit_reorder, edit_supplier.strip(), edit_contact.strip()
                )
                st.success(f"Updated **{edit_name}**")
                st.cache_resource.clear()
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")

        if delete:
            try:
                delete_item(selected_id)
                st.success(f"Deleted item #{selected_id}")
                st.cache_resource.clear()
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
