# google_sheets.py

import os
import json
import base64
from fuzzywuzzy import process
import gspread
from google.oauth2.service_account import Credentials
from config import SPREADSHEET_ID, WORKSHEET_NAME

# Google Sheets API scope
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# Load credentials (works for local or Fly.io secret)
if "GOOGLE_CREDS" in os.environ:
    creds_json = json.loads(base64.b64decode(os.environ["GOOGLE_CREDS"]).decode("utf-8"))
    creds = Credentials.from_service_account_info(creds_json, scopes=SCOPES)
else:
    creds = Credentials.from_service_account_file("service_account.json", scopes=SCOPES)

# Connect to the sheet
client = gspread.authorize(creds)
sheet = client.open_by_key(SPREADSHEET_ID).worksheet(WORKSHEET_NAME)


def get_existing_columns():
    """Return list of existing column headers."""
    headers = sheet.row_values(1)
    return headers


def update_sheet(updates: dict):
    """
    Update Google Sheet with new values.

    Args:
        updates: dict of {name: value} pairs

    Returns:
        dict with status:
            - "ok" if update succeeded
            - "missing" if some names were not found, with close-match suggestions
    """
    headers = get_existing_columns()
    missing = {}

    # Build a row aligned with the headers
    new_row = [""] * len(headers)

    for name, value in updates.items():
        if name in headers:
            idx = headers.index(name)
            new_row[idx] = value
        else:
            # Suggest closest matches
            close_matches = process.extract(name, headers, limit=3)
            missing[name] = [m[0] for m in close_matches if m[1] > 60]

    if missing:
        # Return missing info without updating the sheet
        return {"status": "missing", "missing": missing}

    # Determine next empty row
    all_values = sheet.get_all_values()
    next_row_index = len(all_values) + 1  # +1 because sheets are 1-indexed

    # Update the new row at that exact position
    sheet.update(f"A{next_row_index}", [new_row])

    return {"status": "ok"}
