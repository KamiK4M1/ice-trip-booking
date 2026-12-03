import argparse
import json
import time
from pathlib import Path

import gspread
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

HERE = Path(__file__).resolve().parent

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.metadata.readonly",
]


def load_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def google_credentials():
    token_path = HERE / "token.json"
    client_path = HERE / "credentials.json"

    if not client_path.exists():
        raise FileNotFoundError(
            "Missing credentials.json. Create an OAuth Desktop client "
            "and place the downloaded file beside bot.py."
        )

    creds = None

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(
            str(token_path), SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(client_path), SCOPES
            )
            creds = flow.run_local_server(
                host="127.0.0.1",
                port=0,
                open_browser=False
            )

        token_path.write_text(
            creds.to_json(),
            encoding="utf-8"
        )

    return creds


def can_edit(drive, spreadsheet_id):
    meta = drive.files().get(
        fileId=spreadsheet_id,
        fields="id,name,capabilities(canEdit)"
    ).execute()

    return (
        bool(meta.get("capabilities", {}).get("canEdit", False)),
        meta.get("name", "")
    )


def validate(booking, config):
    ranges = config.get("room_name_ranges", {})

    # Number of name slots for each room
    room_slots = {
        "H23/1": 2
    }

    default_slots = 4

    for room, names in booking["rooms"].items():

        expected_slots = room_slots.get(room, default_slots)

        if len(names) != expected_slots:
            raise ValueError(
                f"{room} must contain exactly "
                f"{expected_slots} name slots."
            )

        if not ranges.get(room):
            raise ValueError(
                f"Missing A1 range for {room}. "
                "Confirm the live Sheet layout first."
            )

        if any(name is None or not str(name).strip() for name in names):
            raise ValueError(
                f"{room} still has blank placeholder names."
            )

    return ranges


def main():
    parser = argparse.ArgumentParser(
        description="Trip H8/H23 booking helper"
    )

    parser.add_argument(
        "--live",
        action="store_true",
        help="Actually write to Google Sheets. Without this flag, dry-run only."
    )

    args = parser.parse_args()

    booking = load_json("booking_data.json")
    config = load_json("config.json")

    creds = google_credentials()

    ranges = validate(booking, config)

    drive = build(
        "drive",
        "v3",
        credentials=creds,
        cache_discovery=False
    )

    spreadsheet_id = booking["spreadsheet_id"]

    print("Signed in. Waiting for Editor permission...")

    while True:
        try:
            editable, title = can_edit(drive, spreadsheet_id)

            if editable:
                print(f"Editor access detected for: {title}")
                break

            print("Still read-only; checking again...")

        except Exception as exc:
            print(f"Permission check failed (will retry): {exc}")

        time.sleep(max(1, int(config.get("poll_seconds", 1))))

    gc = gspread.authorize(creds)
    sh = gc.open_by_key(spreadsheet_id)

    updates = []

    for room, names in booking["rooms"].items():
        updates.append({
            "range": ranges[room],
            "values": [names]
        })

    if not args.live:
        print("\nDRY RUN ONLY — no cells were changed.")

        for item in updates:
            print(item["range"], "=>", item["values"])

        print("\nAfter checking every A1 range, run again with --live.")
        return

    # Re-check permission immediately before writing
    editable, _ = can_edit(drive, spreadsheet_id)

    if not editable:
        raise PermissionError(
            "Editor access is no longer available; refusing to write."
        )

    sh.values_batch_update({
        "valueInputOption": "RAW",
        "data": updates
    })

    # Read back and verify every configured range
    for item in updates:
        actual = sh.values_get(item["range"]).get("values", [])
        expected = item["values"]

        if actual != expected:
            raise RuntimeError(
                f"Verification mismatch in {item['range']}: "
                f"expected {expected}, got {actual}"
            )

    print(
        "\nSUCCESS: all room name ranges were written and verified."
    )


if __name__ == "__main__":
    main()
