# Mana Illu (మన ఇల్లు)

A warm, bilingual (Telugu & English) smart home and family management web application built with **Python Flask**, designed to run on an always-on living room laptop while remaining responsive for family mobile devices.

---

## Phase 1 & Phase 2 Scope

- **Phase 1 — Foundation & Dashboard**: Application factory, Flask Blueprints, vintage Telugu newspaper + Andhra verandah aesthetic, Warm Light & Evening Dark themes, live Telugu clock/greeting, weather placeholder, daily quote, room status preview, schedule, groceries, and family noticeboard.
- **Phase 2 — SQLite Database & Family Task Manager**:
  - Automatic SQLite database initialization at `instance/mana_illu.db` via `app/database.py` with foreign keys and constraints.
  - Seeded placeholder `family_members` profiles (`Amma`, `Nanna`, `Akka`, `Thammudu`) and persistent `tasks` table.
  - Dedicated `tasks` blueprint (`/tasks`, `/api/tasks`, `/api/family`, plus `POST`/`PUT`/`DELETE`/`PATCH` endpoints).
  - Live async task creation, editing, deletion, completion toggling, shared/personal classification, priority, due date, and member/status filtering directly on the dashboard and on `/tasks`.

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
    ├── database.py           # SQLite initialization, schema & seed data
    ├── extensions.py         # Shared extension hooks
    ├── blueprints/
    │   ├── __init__.py       # Central blueprint registration
    │   ├── dashboard/
    │   │   ├── __init__.py   # Dashboard blueprint definition
    │   │   ├── routes.py     # Dashboard view route (/)
    │   │   └── placeholder_data.py
    │   └── tasks/
    │       ├── __init__.py   # Tasks blueprint definition
    │       ├── routes.py     # Task CRUD & JSON API routes
    │       └── services.py   # Parameterized SQL queries & validation
    ├── templates/
    │   ├── base.html         # Shared shell, sidebar, theme loader & mobile topbar
    │   ├── partials/
    │   │   ├── _task_row.html
    │   │   └── _task_edit_modal.html
    │   ├── dashboard/
    │   │   └── index.html    # Responsive home dashboard
    │   └── tasks/
    │       └── index.html    # Dedicated family task manager
    └── static/
        ├── images/
        │   ├── family-logo-default.svg      # Generic non-personal fallback emblem
        │   └── andhra-verandah-bg.svg       # Nostalgic Andhra verandah & coconut backdrop
        ├── css/
        │   ├── variables.css # Light & dark theme design tokens
        │   ├── base.css      # Layout, sidebar navigation & reusable panel styles
        │   ├── dashboard.css # Dashboard grid & widget styles
        │   └── tasks.css     # Task manager & modal styles
        └── js/
            ├── theme.js      # Theme persistence, mobile drawer & coming-soon toast
            ├── dashboard.js  # Live clock & Telugu greeting updates
            └── tasks.js      # Async task CRUD, filtering & profile selector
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
