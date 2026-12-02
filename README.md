# Trip Auto Booker — H8 (Android/Termux)

## Current booking data
- H8/1: Website, Pete, Ravit, Kaoklong
- H8/2: Saifa, [name pending], [name pending], [name pending]
- H8/3: Zen, Bowky, [name pending], [name pending]
- H8/4: Nano, [name pending], [name pending], [name pending]

The numeric placeholders from the chat are stored as null and will NOT be submitted.

## Important safety defaults
- Dry-run is the default. The script will not write unless run with `--live`.
- It refuses to write if any names are still missing.
- It refuses to write until exact A1 ranges for each room are configured.
- It checks the signed-in Google account's Drive `capabilities.canEdit` and verifies values after writing.
- It writes only the four configured Name ranges; it does not claim rooms or bypass access controls.

## Setup on Android
1. Install Termux from a trusted source and open it.
2. Run:
   ```
   pkg update && pkg install python
   pip install -r requirements.txt
   ```
3. In Google Cloud Console, create a project, enable Google Drive API and Google Sheets API, then create an OAuth Client ID for a Desktop app. Download its JSON as `credentials.json` into this folder.
4. Run `python bot.py` once and complete Google sign-in in the browser. The signed-in account must be the same account that the organizer grants Editor access to.
5. Confirm `room_name_ranges` in `config.json` match the exact four-cell horizontal Name rows (`P:S`) on the `house booking` tab.
6. Fill all pending names in `booking_data.json`.
7. Test with `python bot.py` (dry-run).
8. Only after confirming the ranges and dry-run output, run `python bot.py --live`.

Keep `credentials.json` and `token.json` private. Never share them or upload them publicly.

## Limitations
This first version is a safe foundation. The actual live Sheet's exact cell coordinates and layout have not yet been confirmed from the PDF alone. The PDF describes room capacities, not the editable Google Sheet cell addresses.
