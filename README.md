# Trip Auto Booker

A lightweight Python helper that monitors a Google Sheet for **Editor** access and automatically fills configured room/slot ranges once editing opens — with dry-run mode, input validation, and post-write verification built in.

Works on **macOS, Linux, Windows, and Android (Termux)**.

## Features
- **Permission polling**: Watches the target Google Sheet via the Drive API (`capabilities.canEdit`) and triggers as soon as Editor access is granted.
- **Dry-run by default**: Running `python bot.py` prints planned writes without modifying the sheet. Live writes require `--live`.
- **Fail-fast validation**: Refuses to run if any configured range or name slot is missing or blank.
- **Batch write & verification**: Writes all room rows in a single batch request (`values_batch_update`) and reads them back to confirm every cell matches.

## Project Structure
- `bot.py` — Main script (OAuth login, permission polling, batch update, verification)
- `booking_data.json` — Target `spreadsheet_id` and room-to-names mapping
- `config.json` — Polling interval (`poll_seconds`) and exact A1 cell ranges (`room_name_ranges`)
- `requirements.txt` — Python dependencies

## Setup

### 1. Install dependencies
**macOS / Linux / Windows:**
```bash
pip install -r requirements.txt
```

**Android (Termux):**
```bash
pkg update && pkg install python
pip install -r requirements.txt
```

### 2. Create Google OAuth credentials
1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create (or select) a project.
2. Enable **Google Drive API** and **Google Sheets API**.
3. Configure the **OAuth consent screen** (if in *Testing* mode, add your Google account under **Test users**).
4. Create an **OAuth Client ID** with application type **Desktop app**.
5. Download the JSON file, rename it to `credentials.json`, and place it in the project root next to `bot.py`.

### 3. Configure your sheet and bookings
1. **`booking_data.json`** — Set `spreadsheet_id` (from the Google Sheet URL: `https://docs.google.com/spreadsheets/d/<SPREADSHEET_ID>/edit`) and fill in all 4 names for each room:
   ```json
   {
     "spreadsheet_id": "YOUR_SPREADSHEET_ID",
     "target_house": "H8",
     "total_people": 16,
     "rooms": {
       "H8/1": ["Name1", "Name2", "Name3", "Name4"],
       "H8/2": ["Name5", "Name6", "Name7", "Name8"]
     }
   }
   ```
2. **`config.json`** — Set the exact 4-cell horizontal A1 range (including the sheet tab name) for each room and your desired polling interval:
   ```json
   {
     "poll_seconds": 3,
     "dry_run_default": true,
     "room_name_ranges": {
       "H8/1": "'house booking'!P20:S20",
       "H8/2": "'house booking'!P21:S21"
     }
   }
   ```
   > Make sure the tab name (e.g. `house booking`) matches the exact tab name in the target spreadsheet.

## Usage

### 1. First-time sign-in & Dry-run (safe test)
```bash
python bot.py
```
- On the first run, the script prints a Google authorization URL. Open it in your browser and sign in with the **same Google account** that will receive Editor access.
- After authorization, `token.json` is saved locally so future runs won't require signing in again.
- Without `--live`, the script will only print the ranges and values it would write without modifying the spreadsheet.

### 2. Live booking
Once you have verified the spreadsheet ID, tab name, ranges, and dry-run output:
```bash
python bot.py --live
```

## Security
- **Never commit or share `credentials.json` or `token.json`.** Both are excluded in `.gitignore`.
- This script does not bypass permissions or access controls; it only writes once the signed-in Google account has legitimate Editor access.
