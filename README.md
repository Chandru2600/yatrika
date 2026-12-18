---
title: Yatrika TravelPlannerAgent
emoji: 🧭
colorFrom: teal
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# Yatrika — The Traveler

**Stay-first AI travel planner for India**

Live app: https://yatrika-wfvo.onrender.com

[![Flask](https://img.shields.io/badge/Flask-3.0.3-000000?logo=flask)](https://flask.palletsprojects.com)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?logo=bootstrap)](https://getbootstrap.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📌 Project Overview

**Yatrika** is a full-stack web application built on a **stay-first architecture**: the base-camp stay is anchored first, and the day-wise itinerary, transit and budget are built around where you sleep — less backtracking, more actual trip.

Yatrika has three parts, because not every trip is the same:

- ⚡ **Express Auto-Pilot** — fast plan with minimal inputs, ready in about 30 seconds.
- 🎨 **Custom Step Studio** — you control every step: destination, days, travellers, budget, stay and places, building the itinerary step by step.
- 🏨 **Stay Manager** — for business and temporary-days travel, like office work or a hospital visit, when you only need to manage your stay. No itinerary, no places — it only manages the stay.

The generated trip includes a day-wise itinerary dossier with timings, an interactive map, a local food guide, a budget breakdown, booking links, PDF download and WhatsApp sharing. Generated trips are saved in the dashboard.

![Yatrika homepage — stay-first travel planner](docs/images/yatrika-home.svg)

*Yatrika homepage: enter any destination in India and plan stay-first.*

---

## ✨ Features

| Module | Description |
|---|---|
| 🤖 **AI Itinerary** | Travel Planner Agent generates day-wise plans with morning/afternoon/evening slots |
| ⚡ **6-Field Rapid Wizard** | Simplified planner with 6 essential fields max (Destination, Start Date, Days, Travelers, Budget, Style) and collapsible Advanced Options; users reach plans in &lt;60s |
| 📋 **Practical-First Layout** | Reordered day view putting timings, costs, addresses, and booking buttons at the top, with cultural narrative, local etiquette, and dialect phrases below |
| 🔄 **Budget Recalculation** | Editing the itinerary or changing days recalculates budget, entry fees, daily averages, timings, and map markers without re-running the wizard |
| 🧹 **Polished Traveler-Facing UI** | User-facing surfaces use intuitive, natural travel language instead of internal engineering jargon |
| ⚡ **Actionable Booking Links** | Instant zero-key deep links to MakeMyTrip, Goibibo, Booking.com, IRCTC, ConfirmTkt, and RedBus prefilled with destination, dates, and traveler counts |
| 🌤 **Weather Module** | 7-day forecast via OpenWeatherMap + Open-Meteo zero-key travel date forecast with dynamic rain/extreme heat badges and indoor/outdoor swap suggestions |
| 🛣 **Turn-by-Turn Road Routing** | Google-Maps-style real road polylines via Open Source Routing Machine (OSRM demo server / configurable `OSRM_BASE_URL`). Interactive MapLibre line rendering, numbered visit markers (🏠 Base Camp, ①, ②, ③, 🏁), expandable turn-by-turn navigation steps per leg, day road summary badge, and zero-crash Haversine fallback |
| 🏨 **Stay Manager** | For business and temporary-days travel — office work, a hospital visit — when you only need to manage your stay. No itinerary, no places; search, compare and select stays, with transport and summary (`/stay-manager`) |
| 🖼 **Exact Landmark Images** | Coordinate-bound Wikimedia Commons geosearch (< 1000m) and an Indian landmark photo registry across Step Studio, Custom Studio, and trip cards, replacing generic placeholder photos with authentic landmark photography |
| 🗺 **Interactive Map** | MapLibre + OpenStreetMap showing attractions, hotels, hospitals |
| 💰 **Budget Planner** | Auto-breakdown across accommodation, food, transport, tickets |
| 🏨 **Hotel Finder** | Budget, mid-range & luxury hotel picks |
| 🚌 **Inter-City Transit** | Railway AI, Flight API, KSRTC Bus, and Car/Bike multi-criteria optimization |
| 🎒 **Packing Assistant** | Destination-specific checklist |
| 🍜 **Local Food Guide** | Data-driven regional culinary discovery via `data/food_guide.csv`: famous must-try dishes and 1–2 curated meal stops along each day's route with multi-tier city/state fallback |
| 🚨 **Emergency Safety Strip** | Persistent 24x7 safety strip on trip view: nearest hospital (curated emergency centers per circuit), National Emergency 112, Ambulance 108, and a GPS location sharing hint (100% offline resilient) |
| 💬 **WhatsApp Share** | Compact trip summary formatted in WhatsApp markdown (*bold*, line breaks) with day highlights, timings, budget, and booking links; 1-click wa.me share with intelligent mobile length truncation |
| 📄 **PDF Export** | Full itinerary export as professional PDF |
| 💳 **Expense Tracker** | Manual expense logging with chart visualization |
| ⭐ **Saved Trips** | Save, manage, and revisit trip plans |
| 🛡 **Admin Panel** | User management, analytics, top destinations chart |

---

## 🏗 Tech Stack

**Frontend**
- HTML5, CSS3, Bootstrap 5.3
- JavaScript (Vanilla ES6+)
- Chart.js 4.4 — pie and bar charts
- MapLibre GL — interactive maps
- OpenStreetMap / Nominatim — geocoding & tile layers

**Backend**
- Python 3.10+
- Flask 3.0 with Blueprints (MVC architecture)
- SQLite (via Python stdlib `sqlite3`)
- ReportLab — PDF generation

**AI Agent Core**
- IBM watsonx.ai Granite narrative layer — a core component of Yatrika
- Stay-first planning pipeline (base-camp stay anchored first)
- Multi-criteria decision optimization for stays, transit and budget

**External APIs**
- OpenWeatherMap API — weather data
- ExchangeRate API — currency conversion
- Nominatim (OpenStreetMap) — free geocoding

---

## 📁 Project Structure

```
TravelPlannerAgent/
│
├── app.py                          # Flask application factory (entry point)
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variable template
│
├── backend/
│   ├── config.py                   # App configuration (dev/prod/test)
│   ├── database/
│   │   └── db.py                   # SQLite init, query helpers
│   ├── models/
│   │   ├── user.py                 # User CRUD + auth helpers
│   │   └── trip.py                 # Trip CRUD, saved trips, expenses
│   ├── routes/
│   │   ├── auth_routes.py          # /auth — register, login, logout
│   │   ├── main_routes.py          # / and /dashboard
│   │   ├── planner_routes.py       # /planner — new trip, view, PDF, map
│   │   └── admin_routes.py         # /admin — users, trips, analytics
│   └── services/
│       ├── granite/
│       │   └── granite_service.py  # IBM Granite API + prompt templates
│       ├── weather/
│       │   └── weather_service.py  # OpenWeatherMap integration
│       ├── routing/
│       │   ├── osrm_client.py      # OSRM demo client with 2-tier cache
│       │   └── route_builder.py    # Multi-waypoint day road route builder
│       └── pdf/
│           └── pdf_service.py      # ReportLab PDF generator
│
├── frontend/
│   ├── templates/
│   │   ├── base.html               # Master template (navbar, footer, flash)
│   │   ├── home.html               # Landing page
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── dashboard/
│   │   │   └── dashboard.html
│   │   ├── planner/
│   │   │   ├── new_trip.html       # Multi-step planner form
│   │   │   ├── view_trip.html      # Full itinerary view (7 tabs)
│   │   │   └── saved_trips.html
│   │   └── admin/
│   │       └── dashboard.html
│   └── static/
│       ├── css/
│       │   └── main.css            # Complete custom CSS (~560 lines)
│       └── js/
│           ├── main.js             # Dark mode, flash, shared utilities
│           ├── wizard.js           # AI Step Studio 5-stage orchestration
│           └── trip_view.js        # Charts, MapLibre map, expense chart
│
└── docs/
    └── README.md                   # This file
```

---

## ⚡ Quick Start

### Prerequisites

- Python 3.10 or higher
- An [IBM Cloud account](https://cloud.ibm.com/registration) (Lite tier is free)
- An [OpenWeatherMap API key](https://openweathermap.org/api) (free tier)

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd TravelPlannerAgent
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
SECRET_KEY=your-secure-random-secret-key-32-chars-minimum
CORS_ALLOWED_ORIGINS=http://localhost:5000,http://127.0.0.1:5000,http://localhost:5001,http://127.0.0.1:5001
IBM_API_KEY=your_ibm_cloud_api_key
IBM_PROJECT_ID=your_watsonx_project_id
IBM_WATSONX_URL=https://us-south.ml.cloud.ibm.com
GRANITE_MODEL_ID=ibm/granite-4-h-small
WEATHER_API_KEY=your_openweathermap_key
OSRM_BASE_URL=https://router.project-osrm.org
```

> **Note on Security:** `SECRET_KEY` is mandatory in development and production (fails fast if unset). User passwords are encrypted using `bcrypt` (12 rounds) with backward compatibility for legacy hashes. CORS is restricted to configurable origins via `CORS_ALLOWED_ORIGINS`.

### 3. Run the Application

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🔑 IBM Cloud Setup Guide

### Step 1: Create IBM Cloud Account
1. Go to [https://cloud.ibm.com/registration](https://cloud.ibm.com/registration)
2. Sign up for a **Lite (free)** account

### Step 2: Create an API Key
1. Go to **Manage → Access (IAM) → API keys**
2. Click **Create an IBM Cloud API key**
3. Copy the API key — you won't see it again
4. Paste it as `IBM_API_KEY` in your `.env` file

### Step 3: Create a watsonx.ai Project
1. Go to [https://dataplatform.cloud.ibm.com](https://dataplatform.cloud.ibm.com)
2. Click **New project → Create an empty project**
3. Copy the **Project ID** from Settings
4. Paste it as `IBM_PROJECT_ID` in your `.env` file

### Step 4: Verify Granite Access
- The model `ibm/granite-13b-instruct-v2` is available on Lite tier
- URL for US-South: `https://us-south.ml.cloud.ibm.com`

---

## 🌤 OpenWeatherMap Setup

1. Register at [https://openweathermap.org/api](https://openweathermap.org/api)
2. Go to **API Keys** in your account
3. Copy the default API key (or create a new one)
4. Paste it as `WEATHER_API_KEY` in your `.env`
5. The free tier supports **1,000 calls/day** — sufficient for development

---

## 🛣 Road Routing & Turn-by-Turn Navigation (OSRM)

Yatrika includes a Google-Maps-style routing engine that calculates true driving paths, road distances, durations, and turn-by-turn navigation steps:

- **Zero-Key Default:** Out of the box, calls the public Open Source Routing Machine demo server (`https://router.project-osrm.org`) with `overview=full` and `steps=true`. No API key required.
- **Configurable `OSRM_BASE_URL`:** Point to any self-hosted or local OSRM backend via `.env` (e.g., `OSRM_BASE_URL=http://localhost:5000`).
- **2-Tier Caching:** Frequently repeated waypoint pairs (Base Camp Stay ↔ Attractions ↔ Railway/Bus stations) are cached in an in-memory dictionary and persisted into the SQLite `osrm_cache` table. Subsequent queries resolve with 0 network calls.
- **Scheduler Feedback:** Driving durations are fed directly back into the itinerary schedule. Time slot windows (`09:00 AM - 11:30 AM`, etc.) automatically reflect actual highway and mountain transit times rather than straight-line guesses.
- **Zero-Crash Resilience:** Enforces a strict 10-second timeout with global exception handling. If the OSRM server is unreachable, slow, or offline, the system seamlessly falls back to the calibrated Indian Road Haversine model (1.3× circuity factor, 35 km/h driving speed) so trip planning never fails.
- **Interactive UI:** Renders colored route polylines on MapLibre GL, numbered markers in visit sequence (`🏠 Base Camp`, `①`, `②`, `③`, `🏁 Return`), expandable turn-by-turn navigation cards, and day circuit badges (`🛣 Total: X km • Y hrs driving`).

---

## 🗄 Database

SQLite database is created automatically at first run:
`backend/database/travel_planner.db`

**Tables:**
- `users` — registration, auth, roles
- `trips` — trip data including AI-generated JSON blobs (with `day_routes` polylines and steps)
- `saved_trips` — user favourites with notes
- `travel_history` — trip ratings and reviews
- `expenses` — manual expense tracking per trip
- `osrm_cache` — persistent SQLite cache for OSRM waypoint routes and turn-by-turn directions

To create an admin user, run Python directly:

```python
python -c "
from backend.database.db import init_db
from backend.models.user import create_user
init_db()
create_user('Admin', 'admin@example.com', 'Admin@1234', role='admin')
print('Admin created')
"
```

---

## 🚀 Deployment

### IBM Cloud Foundry (Lite)

```bash
# Login to IBM Cloud
ibmcloud login

# Target Cloud Foundry
ibmcloud target --cf

# Create a Procfile
echo "web: gunicorn app:create_app()" > Procfile

# Create manifest.yml
cat > manifest.yml << EOF
applications:
- name: ai-travel-planner
  memory: 256M
  instances: 1
  buildpacks:
    - python_buildpack
  command: gunicorn "app:create_app()"
  env:
    IBM_API_KEY: YOUR_KEY
    IBM_PROJECT_ID: YOUR_PROJECT
    WEATHER_API_KEY: YOUR_WEATHER_KEY
    SECRET_KEY: YOUR_SECRET
EOF

# Push
ibmcloud cf push
```

### IBM Code Engine

```bash
# Build image (requires Docker)
docker build -t ai-travel-planner .

# Push to IBM Container Registry
ibmcloud cr push us.icr.io/<namespace>/ai-travel-planner

# Deploy
ibmcloud ce application create \
  --name ai-travel-planner \
  --image us.icr.io/<namespace>/ai-travel-planner \
  --port 5000 \
  --env IBM_API_KEY=xxx \
  --env IBM_PROJECT_ID=xxx
```

---

## 🧪 Testing

```bash
# Check all routes
python -c "
from app import create_app
app = create_app()
with app.test_client() as c:
    for rule in app.url_map.iter_rules():
        print(rule)
"

# Test Granite connection (requires valid IBM keys)
python -c "
from backend.services.granite.granite_service import call_granite
result = call_granite('Say hello in one sentence.')
print(result)
"

# Test weather service
python -c "
from backend.services.weather.weather_service import get_current_weather
print(get_current_weather('Paris'))
"
```

---

## 🔧 Common Errors & Fixes

| Error | Cause | Fix |
|---|---|---|
| `401 Unauthorized` from Granite | Invalid IBM API key | Re-generate key in IBM Cloud IAM |
| `404 Not Found` from watsonx | Wrong project ID or region URL | Verify project ID and URL matches your region |
| `Weather data unavailable` | Invalid/expired weather key | Check OpenWeatherMap dashboard |
| `ModuleNotFoundError: reportlab` | Missing dependency | Run `pip install reportlab` |
| Database error on first run | Permissions issue | Run `mkdir -p backend/database` first |
| `CSRF` or session errors | Missing `SECRET_KEY` | Set `SECRET_KEY` in `.env` |

---

## 🏛 Architecture

```
Browser → Flask (app.py)
           ├── Routes (Blueprints)
           │   ├── auth_routes  → User Model   → SQLite
           │   ├── main_routes  → Dashboard
           │   ├── planner_routes → Granite Service → IBM watsonx.ai
           │   │                → Weather Service → OpenWeatherMap
           │   │                → PDF Service    → ReportLab
           │   └── admin_routes → Analytics
           └── Templates (Jinja2 + Bootstrap 5)
```

---

## 📖 IBM Granite Prompts

The system uses **4 optimized prompts** per trip generation:

1. **Itinerary Prompt** — Day-wise schedule with morning/afternoon/evening slots, food, tips
2. **Budget Prompt** — Detailed cost breakdown with percentage allocations
3. **Hotel Prompt** — Tiered recommendations (budget/mid-range/luxury) with amenities
4. **Transport Prompt** — Mode comparisons with cost and time estimates

All prompts request **structured JSON output** for reliable parsing.

---

## 👨‍💻 Author
Yatrika — stay-first AI travel planner, with the IBM watsonx.ai Granite narrative layer as a core component.

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
