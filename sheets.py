"""
Google Sheets helper module.
Provides functions to read/write inventory data from Google Sheets.
"""

import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import pandas as pd
from datetime import datetime


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


@st.cache_resource(ttl=300)
def get_client():
    """Returns an authenticated gspread client using Streamlit secrets."""
    creds_dict = dict(st.secrets["gcp_service_account"])
    creds = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    client = gspread.authorize(creds)
    return client


def get_spreadsheet():
    """Returns the inventory spreadsheet."""
    client = get_client()
    sheet_name = st.secrets["google_sheets"]["spreadsheet_name"]
    return client.open(sheet_name)


def get_inventory():
    """Returns all inventory items as a DataFrame."""
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet("inventory")
    records = worksheet.get_all_records()
    if not records:
        return pd.DataFrame(columns=[
            "item_id", "item_name", "category", "current_stock",
            "unit", "reorder_level", "supplier_name", "supplier_contact"
        ])
    df = pd.DataFrame(records)
    # Ensure numeric columns
    df["item_id"] = pd.to_numeric(df["item_id"], errors="coerce").fillna(0).astype(int)
    df["current_stock"] = pd.to_numeric(df["current_stock"], errors="coerce").fillna(0).astype(int)
    df["reorder_level"] = pd.to_numeric(df["reorder_level"], errors="coerce").fillna(0).astype(int)
    return df


def get_low_stock_items():
    """Returns items where current_stock <= reorder_level."""
    df = get_inventory()
    if df.empty:
        return df
    return df[df["current_stock"] <= df["reorder_level"]]


def update_stock(item_id, change, notes=""):
    """
    Updates the stock of an item and logs the transaction.
    change: positive for stock in, negative for stock out.
    """
    spreadsheet = get_spreadsheet()
    inv_sheet = spreadsheet.worksheet("inventory")
    txn_sheet = spreadsheet.worksheet("transactions")

    # Find the row for this item
    records = inv_sheet.get_all_records()
    row_index = None
    item_name = ""
    current_stock = 0

    for i, record in enumerate(records):
        if int(record["item_id"]) == int(item_id):
            row_index = i + 2  # +2: 1-indexed + header row
            item_name = record["item_name"]
            current_stock = int(record["current_stock"])
            break

    if row_index is None:
        raise ValueError(f"Item ID {item_id} not found.")

    new_stock = current_stock + change
    if new_stock < 0:
        raise ValueError(f"Cannot reduce stock below 0. Current: {current_stock}, Change: {change}")

    # Update the current_stock column (column D = index 4)
    inv_sheet.update_cell(row_index, 4, new_stock)

    # Log the transaction
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    change_str = f"+{change}" if change > 0 else str(change)
    txn_sheet.append_row([timestamp, int(item_id), item_name, change_str, notes])

    return new_stock


def get_transactions(limit=50):
    """Returns recent transactions as a DataFrame."""
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet("transactions")
    records = worksheet.get_all_records()
    if not records:
        return pd.DataFrame(columns=["timestamp", "item_id", "item_name", "change", "notes"])
    df = pd.DataFrame(records)
    # Return most recent first
    return df.iloc[::-1].head(limit).reset_index(drop=True)


def add_item(item_name, category, current_stock, unit, reorder_level, supplier_name, supplier_contact):
    """Adds a new item to the inventory sheet."""
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet("inventory")
    records = worksheet.get_all_records()

    # Generate next item_id
    if records:
        max_id = max(int(r["item_id"]) for r in records)
        new_id = max_id + 1
    else:
        new_id = 1

    worksheet.append_row([
        new_id, item_name, category, int(current_stock),
        unit, int(reorder_level), supplier_name, supplier_contact
    ])
    return new_id


def delete_item(item_id):
    """Deletes an item from the inventory sheet by item_id."""
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet("inventory")
    records = worksheet.get_all_records()

    for i, record in enumerate(records):
        if int(record["item_id"]) == int(item_id):
            worksheet.delete_rows(i + 2)  # +2: 1-indexed + header
            return True
    return False


def update_item(item_id, item_name, category, current_stock, unit, reorder_level, supplier_name, supplier_contact):
    """Updates an existing item in the inventory sheet."""
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet("inventory")
    records = worksheet.get_all_records()

    for i, record in enumerate(records):
        if int(record["item_id"]) == int(item_id):
            row_index = i + 2
            worksheet.update(f"A{row_index}:H{row_index}", [[
                int(item_id), item_name, category, int(current_stock),
                unit, int(reorder_level), supplier_name, supplier_contact
            ]])
            return True
    return False
