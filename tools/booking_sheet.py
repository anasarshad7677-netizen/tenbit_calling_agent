from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "client_config.json"
LOCAL_CSV = BASE_DIR / "data" / "bookings.csv"

COLUMNS = [
    "Timestamp",
    "Client Name",
    "Contact",
    "Product Interest",
    "Preferred Time",
    "Notes",
]


def load_client_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def _append_local_csv(row: list[str]) -> dict:
    LOCAL_CSV.parent.mkdir(parents=True, exist_ok=True)
    file_exists = LOCAL_CSV.exists()
    with LOCAL_CSV.open("a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(COLUMNS)
        writer.writerow(row)
    return {"status": "saved_local_csv", "path": str(LOCAL_CSV), "row": row}


def book_meeting(
    name: str,
    contact: str,
    product: str,
    preferred_time: str,
    notes: str = "",
) -> dict:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    row = [timestamp, name.strip(), contact.strip(), product.strip(), preferred_time.strip(), notes.strip()]

    cfg = load_client_config()
    sheet_id = (cfg.get("sheet_id") or "").strip()
    creds_path = os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON", "").strip()

    # Use Google Sheets if configured; otherwise save locally to CSV
    if sheet_id and sheet_id != "YOUR_GOOGLE_SHEET_ID" and creds_path and Path(creds_path).exists():
        import gspread
        from google.oauth2.service_account import Credentials

        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        creds = Credentials.from_service_account_file(creds_path, scopes=scopes)
        gc = gspread.authorize(creds)
        ws = gc.open_by_key(sheet_id).sheet1

        if not ws.row_values(1):
            ws.append_row(COLUMNS)
        ws.append_row(row)
        return {"status": "saved_google_sheet", "sheet_id": sheet_id, "row": row}

    return _append_local_csv(row)


if __name__ == "__main__":
    result = book_meeting(
        name="Ali Khan",
        contact="0300-1234567",
        product="Productive Timer",
        preferred_time="Tomorrow 3 PM",
        notes="Wants a quick demo for a 15-person team",
    )
    print(json.dumps(result, indent=2))