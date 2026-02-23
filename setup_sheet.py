"""
One-time setup script to populate a Google Sheet with inventory tabs and sample data.

BEFORE RUNNING THIS SCRIPT:
  1. Go to https://sheets.google.com and create a new spreadsheet named "Inventory System"
  2. Share it with: invetory-bot@inventory-system-488316.iam.gserviceaccount.com (Editor access)
  3. Then run: python setup_sheet.py
"""

import gspread
from google.oauth2.service_account import Credentials

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

# Load credentials from the JSON key file
CREDS_FILE = "/Users/cjcarito/Downloads/inventory-system-488316-1727c9edcade.json"
SPREADSHEET_NAME = "Inventory System"


def setup():
    print("🔐 Authenticating with Google...")
    creds = Credentials.from_service_account_file(CREDS_FILE, scopes=SCOPES)
    client = gspread.authorize(creds)

    # Open an EXISTING spreadsheet (user must create & share it first)
    try:
        spreadsheet = client.open(SPREADSHEET_NAME)
        print(f"📊 Found spreadsheet: {SPREADSHEET_NAME}")
    except gspread.SpreadsheetNotFound:
        print(f"\n❌ Spreadsheet '{SPREADSHEET_NAME}' not found!")
        print(f"\n📌 Please do the following:")
        print(f"   1. Go to https://sheets.google.com")
        print(f"   2. Create a new spreadsheet named exactly: {SPREADSHEET_NAME}")
        print(f"   3. Click Share → add this email as Editor:")
        print(f"      invetory-bot@inventory-system-488316.iam.gserviceaccount.com")
        print(f"   4. Run this script again: python setup_sheet.py")
        return

    # ── Inventory Tab ──────────────────────────────────────────────
    print("📋 Setting up 'inventory' tab...")
    try:
        inv_sheet = spreadsheet.worksheet("inventory")
        inv_sheet.clear()
    except gspread.WorksheetNotFound:
        inv_sheet = spreadsheet.add_worksheet(title="inventory", rows=100, cols=8)

    # Headers
    inv_headers = [
        "item_id", "item_name", "category", "current_stock",
        "unit", "reorder_level", "supplier_name", "supplier_contact"
    ]
    inv_sheet.update("A1:H1", [inv_headers])

    # Sample Data (milk tea shop items)
    sample_inventory = [
        [1, "Taro Powder", "Milk Tea Powder", 15, "bags", 5, "ABC Supplies", "09171234567"],
        [2, "Classic Milk Tea Powder", "Milk Tea Powder", 8, "bags", 5, "ABC Supplies", "09171234567"],
        [3, "Wintermelon Powder", "Milk Tea Powder", 3, "bags", 5, "ABC Supplies", "09171234567"],
        [4, "Okinawa Powder", "Milk Tea Powder", 12, "bags", 5, "ABC Supplies", "09171234567"],
        [5, "Brown Sugar Syrup", "Syrup", 6, "bottles", 3, "Sweet Co.", "09189876543"],
        [6, "Vanilla Syrup", "Syrup", 2, "bottles", 3, "Sweet Co.", "09189876543"],
        [7, "Caramel Syrup", "Syrup", 7, "bottles", 3, "Sweet Co.", "09189876543"],
        [8, "Black Pearl (Boba)", "Toppings", 20, "packs", 10, "Boba King", "09201112233"],
        [9, "Cream Cheese Foam", "Toppings", 4, "packs", 5, "Dairy Fresh", "09214455667"],
        [10, "Plastic Cups (L)", "Packaging", 150, "pcs", 50, "PackMart", "09227788990"],
        [11, "Plastic Cups (M)", "Packaging", 30, "pcs", 50, "PackMart", "09227788990"],
        [12, "Cup Lids", "Packaging", 200, "pcs", 50, "PackMart", "09227788990"],
        [13, "Straws", "Packaging", 180, "pcs", 50, "PackMart", "09227788990"],
        [14, "Non-dairy Creamer", "Creamer", 10, "bags", 5, "ABC Supplies", "09171234567"],
        [15, "Fresh Milk", "Creamer", 8, "liters", 5, "Dairy Fresh", "09214455667"],
    ]
    inv_sheet.update(f"A2:H{len(sample_inventory) + 1}", sample_inventory)

    # ── Transactions Tab ───────────────────────────────────────────
    print("📝 Setting up 'transactions' tab...")
    try:
        txn_sheet = spreadsheet.worksheet("transactions")
        txn_sheet.clear()
    except gspread.WorksheetNotFound:
        txn_sheet = spreadsheet.add_worksheet(title="transactions", rows=1000, cols=5)

    txn_headers = ["timestamp", "item_id", "item_name", "change", "notes"]
    txn_sheet.update("A1:E1", [txn_headers])

    # ── Delete default Sheet1 if it exists ─────────────────────────
    try:
        default_sheet = spreadsheet.worksheet("Sheet1")
        spreadsheet.del_worksheet(default_sheet)
        print("🗑️  Removed default 'Sheet1'")
    except gspread.WorksheetNotFound:
        pass

    # ── Bold the headers ───────────────────────────────────────────
    inv_sheet.format("A1:H1", {"textFormat": {"bold": True}})
    txn_sheet.format("A1:E1", {"textFormat": {"bold": True}})

    print("\n✅ Setup complete!")
    print(f"📎 Spreadsheet URL: {spreadsheet.url}")
    print(f"\n📌 NEXT STEP: Run the app with: streamlit run app.py")


if __name__ == "__main__":
    setup()
