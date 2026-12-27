# Umrah pilgrim registration

Arabic (RTL) registration system: trips, groups, pilgrims (from passport MRZ), hotels and rooms.

## Architecture
- `common/`: configuration, encryption, MRZ parser, business rules, database, web UI.
- `services/`: passport reader adapters and `RegistrationService`, which holds all validation
  and writes. Each write runs in a `BEGIN IMMEDIATE` transaction with the rule checks inside it.
- `local/` and `web/`: entry points of the two editions.
- `common/templates/` and `static/`: the agency's dashboard design. Styles, fonts and icons are
  served locally, so the pages need no internet connection.

After changing classes in the templates, rebuild the stylesheet:

    npx tailwindcss@3 -c assets/tailwind.config.js -i assets/input.css -o static/app.css --minify

## Install (Python 3.11+)
    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt

## Environment variables
| Variable | Meaning |
|---|---|
| `UMRAH_SECRET` | Required, 32+ characters. Encrypts passport numbers. Never change or lose it. |
| `UMRAH_ADMIN_PASSWORD` | 12+ characters. Required for the web edition, or when `UMRAH_LOGIN=1`. |
| `UMRAH_LOGIN` | `1` turns on login in the local edition. |
| `UMRAH_DB` | Database path (default: `umrah.db` in the project folder). |
| `UMRAH_HOST` | Local edition bind address (default `0.0.0.0`). |
| `UMRAH_PORT` | Port for the Waitress server (default `8000`). |
| `UMRAH_VALIDITY_DAYS` | Required passport validity after return (default `180`). |

Generate a secret ONCE, then store it safely:

    python -c "import secrets; print(secrets.token_urlsafe(48))"

Linux/macOS:

    export UMRAH_SECRET='paste-the-generated-value'
    export UMRAH_ADMIN_PASSWORD='choose-a-long-password'

Windows PowerShell:

    $env:UMRAH_SECRET = 'paste-the-generated-value'
    $env:UMRAH_ADMIN_PASSWORD = 'choose-a-long-password'

## Set up and run
    python init_db.py
    python seed_demo.py       # optional demo data; do not run on your real database

Local network edition (open http://127.0.0.1:8000, or the PC's IP from other devices):

    python local/run.py

Without `UMRAH_LOGIN=1`, anyone on the network can read and add records. Turn login on,
and use it only on a trusted network (traffic is plain HTTP).

Web hosting edition (Linux; Gunicorn does not run on Windows):

    gunicorn --workers 1 --threads 4 --bind 127.0.0.1:8000 web.wsgi:app

It requires an HTTPS reverse proxy that sends the forwarded headers. Nginx example:

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

## Tests and packaging
    python -m pytest
    python make_zip.py

## Reading passports
In the registration form:
- **Photo**: choose or take a photo of the passport's data page. The photo is read **inside the
  browser** (tesseract.js with the MRZ model in `static/ocr/`). Only the two MRZ lines are sent to
  the server, which accepts them only if every MRZ check digit is valid. The photo is never uploaded
  or stored. No program needs to be installed on the server or the PC.
- **IDBox**: press the IDBox button, then place the passport. This works if the device types the
  two MRZ lines like a keyboard (set the keyboard layout to English/French while scanning).
  If it only works through the vendor SDK, implement `IDBoxSDKReader.read()` in `services/idbox.py`.

Always compare names, nationality and sex with the passport: check digits do not cover them.

The first photo read downloads about 15 MB of OCR files into the browser; later reads are instant.
The browser must allow WebAssembly (all current browsers do). The files in `static/ocr/` are
tesseract.js 7.0.0 (Apache-2.0) and the MRZ model from DoubangoTelecom/tesseractMRZ (BSD-3);
see `static/ocr/LICENSES.txt` and `static/ocr/tessdata/LICENSE.txt`.

## Upgrading from the first version
Stop the server, back up `umrah.db`, keep the same `UMRAH_SECRET`, then run `python init_db.py`.

## Backups
Back up the database together with `UMRAH_SECRET` (store the key separately and securely).
Without the key, passport numbers cannot be recovered. While the server runs, do not copy only
`umrah.db` (recent data may be in `umrah.db-wal`); use:

    python -c "import sqlite3; s=sqlite3.connect('umrah.db'); d=sqlite3.connect('backup.db'); s.backup(d); d.close(); s.close()"

## Known limitations
- SQLite suits a single writer or light multi-user use.
- The IDBox SDK is not included. It must be integrated on the workstation that has the device.
- Accommodations and rooms cannot be edited or deleted from the interface.
- Going over the seat count shows a warning but does not block registration.
- Room category in a booking is for pricing; rooming is done separately on the rooms page.
- Passports whose birth month or day is unknown (`<<` in the MRZ date) are rejected.
- MRZ check digits do not cover names, nationality or sex: check them against the passport.
- MRZ names are in Latin letters and may be truncated.
- Only the passport number is encrypted. Names, phones, payments and dates are stored in clear:
  protect the database file and its backups.
- Users are limited by section, not by agency branch: a user who can see customers sees all of them.
- Passport numbers and customer photos are encrypted; other data is not.
- Login throttling is kept in memory and resets when the server restarts.

## Agents, cash box, rooming and recycle bin
- Agents (intermediaries) are managed at `/agents` (permission `agents`); accounting shows income and debts per agent.
- The cash box at `/accounting` records deposits and withdrawals.
- Portal credentials on the agency page are admin only and Fernet-encrypted.
- `/log` (admin) shows the operation log and restores deleted or edited records (snapshots are encrypted).
- Upgrading rebuilds some tables; a `*.before-upgrade-*.db` copy is written first.

## Trip import, rooming board and calls
- **Import**: the trip page has an "Import from Excel / CSV" button and a template download. Files
  are read with `services/importer.py` and every row goes through the same rules as a manual
  booking (`RegistrationService.save_in`). The whole file is one transaction: one bad row rejects
  the file and the message names the line number. Infants are linked to an adult by name
  ("الوالد"); the companion column ("المعتمر الرئيسي") works the same way.
- **Rooming board** (`/accommodations/<id>`): drag travellers into rooms, or use the "تسكين"
  button for touch screens; an infant follows its parent. Rooms have a type (`ROOM_TYPES`), a
  category (family / men / women, checked against sex) and a note. The board is driven by the
  `/api/accommodations/<id>/…` JSON routes, which return the whole board after each change.
- **Calls**: double-clicking a traveller's row (dashboard or board) opens `tel:` with the phone.
- **Status**: each trip shows the per-hotel room table with a SUM line.

