# Raksha

Raksha is a safety-aware walking navigation app. It compares alternative
routes and recommends the one with the best estimated safety score, based on
streetlight coverage, nearby open shops and human activity.

## Features
- Alternative walking routes between two points (OpenRouteService, OpenStreetMap data)
- Safety scoring per route: lighting, activity, shops, overall score
- Recommended (safest) route highlighted
- Feedback form: rate a route and report poorly lit or isolated spots
- SOS button: demo alert showing the user's coordinates (simulation only)

## Tech stack
- Frontend: React, Vite, Leaflet, OpenStreetMap tiles
- Backend: Flask, Flask-CORS
- Routing: OpenRouteService
- Safety data: OpenStreetMap-derived datasets for the Gachibowli / DLF Cyber City area

## Project structure
backend/    Flask API, routing, safety scoring, datasets
frontend/   React app

## How to run

### Backend
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
Create backend/.env containing: ORS_KEY=your_openrouteservice_key
python app.py

### Frontend
cd frontend
npm install
npm run dev

The frontend expects the backend at http://localhost:5000
(set in frontend/.env as VITE_API_BASE_URL).

## API
- POST /api/routes    { start_lat, start_lon, end_lat, end_lon } -> routes with safety scores
- POST /api/feedback  { route_id, rating (1-5), note }           -> { status: "saved" }
- POST /api/sos       { lat, lon }                               -> demo alert
- GET  /api/health

## Limitations
- Safety scores are estimates from sample data; they are not guarantees of safety.
- Coverage is limited to a 1.5 km radius around DLF Cyber City, Hyderabad.
- Incident data is simulated and unverified.
- The SOS feature is a simulation and does not contact any emergency service.

## Team
srinidhi.a
vignathi.b
tejasri.m
