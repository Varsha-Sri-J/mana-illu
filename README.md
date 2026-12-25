# Mana Illu (మన ఇల్లు)

A warm, bilingual (Telugu & English) smart home and family management web application built with **Python Flask**, designed to run on an always-on living room laptop while remaining responsive for family mobile devices.

---

## Phase 1 Scope

Phase 1 establishes the **modular application foundation** and the **main home dashboard** using placeholder data:

- **Application Factory & Blueprints**: Clean separation of config, extensions, blueprints, templates, and static assets.
- **Database Ready**: Configured with `Flask-SQLAlchemy` using local SQLite (`instance/mana_illu.db`) by default, with `DATABASE_URL` support for PostgreSQL migration in later phases.
- **Warm Household Aesthetic**: Cream, earthy brown, muted terracotta, and olive green palette with **Warm Light** and **Evening Dark** modes.
- **Living-Room & Mobile Dashboard**:
  - Live date, time, and Telugu weekday
  - Time-aware Telugu & English greeting
  - Weather placeholder card
  - Bilingual daily family quote
  - Room status preview cards (ESP32-ready layout)
  - Today's schedule
  - Interactive household tasks checklist (client-side state in Phase 1)
  - Grocery reminders
  - Family announcements board

---

## Project Structure

```text
mana-illu/
├── .env.example              # Environment variable template
├── .gitignore                # Git ignore rules (venv, .env, SQLite db, cache)
├── README.md                 # Project documentation & setup guide
├── requirements.txt          # Python dependencies
├── config.py                 # Development & Production config (SQLite / PostgreSQL)
├── run.py                    # Local development & home LAN server entry point
└── app/
    ├── __init__.py           # Flask application factory (create_app)
    ├── extensions.py         # Shared SQLAlchemy db instance
    ├── blueprints/
    │   ├── __init__.py       # Central blueprint registration
    │   └── dashboard/
    │       ├── __init__.py   # Dashboard blueprint definition
    │       ├── routes.py     # Dashboard view route (/)
    │       └── placeholder_data.py
    ├── templates/
    │   ├── base.html         # Shared shell, sidebar, theme loader & mobile topbar
    │   └── dashboard/
    │       └── index.html    # Responsive home dashboard
    └── static/
        ├── images/
        │   ├── family-logo.jpg              # Local family portrait logo (gitignored)
        │   └── andhra-verandah-bg.svg       # Nostalgic Andhra verandah & coconut backdrop
        ├── css/
        │   ├── variables.css # Light & dark theme design tokens
        │   ├── base.css      # Layout, sidebar navigation & reusable card/badge styles
        │   └── dashboard.css # Dashboard grid & widget styles
        └── js/
            ├── theme.js      # Theme persistence, mobile drawer & coming-soon toast
            └── dashboard.js  # Live clock, Telugu greeting updates & task counter
```

---

## Setup & Running Locally

### 1. Create and activate a virtual environment

```bash
cd mana-illu
python3 -m venv .venv
source .venv/bin/activate
```

On Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables (optional)

```bash
cp .env.example .env
```

Edit `.env` to set a strong `SECRET_KEY` when deploying for your household. By default, the app uses SQLite at `instance/mana_illu.db`.

### 4. Run the application

```bash
python run.py
```

Open in your browser:
- On the living room laptop: `http://localhost:5000`
- On phones/tablets connected to the same home Wi-Fi: `http://<laptop-local-ip>:5000`

---

## Future Phases Roadmap

The folder structure and sidebar are prepared for upcoming modular blueprints:
- **Phase 2+**: SQLite models & persistence (tasks, groceries, calendar, family announcements, profiles)
- **Bilingual Toggle**: Full Telugu & English translation dictionary
- **Smart Home**: ESP32 sensor feeds, smart fan control, NFC tags, and room status endpoints
- **Family Hub**: Photo wall, digital sticky notes, voice/text reminders, private budgets, guest mode
- **PWA & Remote Access**: Installable mobile web app manifest, service worker, and PostgreSQL switch via `DATABASE_URL`
