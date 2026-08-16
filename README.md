# tara-g

A Streamlit inventory management system built for a small retail operation (the sample data ships with milk tea shop items — powders, syrups, toppings, packaging). It replaces a spreadsheet-only workflow with a small web app that stays backed by Google Sheets, so anyone comfortable opening a sheet can still audit the raw data directly.

## What it does

- **Role-based access.** Staff can log stock in/out. Admins additionally see a dashboard and a full master list with CRUD.
- **Stock In / Stock Out.** Pick an item, enter a quantity, and log a transaction with an optional note. Every change is timestamped and written to a `transactions` sheet.
- **Dashboard.** Total items, low-stock count, and category count as summary metrics, a low-stock alert table, a stock-by-category bar chart, and a filterable/downloadable transaction history (Today / This Week / This Month / All Time / Custom Range, exportable to CSV).
- **Master List.** Add, edit, and delete inventory items — name, category, stock level, unit, reorder level, and supplier details — directly from the UI.
- **Low stock alerts.** Items are automatically flagged once `current_stock` drops to or below their configured `reorder_level`.

## How it's built

- **Streamlit** for the UI, with custom CSS for a dark, tab-based layout and a hidden sidebar.
- **gspread** + a Google service account for reading and writing the backing spreadsheet (`inventory` and `transactions` worksheets).
- **pandas** for shaping the sheet data into tables and the category chart.
- Login is a simple username/password check against credentials stored in `st.secrets` (`secrets.toml`) — no external auth provider.

## Setup

1. Create a Google Sheet named `Inventory System` and share it (Editor access) with your service account email.
2. Fill in `.streamlit/secrets.toml` with `gcp_service_account` credentials, the `google_sheets.spreadsheet_name`, and an `auth.users` block (username → name/email/password/role).
3. Run `python setup_sheet.py` once to create the `inventory` and `transactions` tabs with headers and sample data.
4. Install dependencies: `pip install -r requirements.txt`
5. Launch the app: `streamlit run app.py`
