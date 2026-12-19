# Raksha – Safety-Aware Navigation

Raksha is a walking navigation app that helps users compare routes and choose a safer option based on available safety information.

## Features
- Shows different walking routes.
- Compares routes using safety scores.
- Highlights the recommended route.
- Allows users to submit feedback.
- Includes a demo SOS button.

## Technologies Used
- **Frontend:** React, Vite, Leaflet
- **Backend:** Python, Flask
- **Maps:** OpenStreetMap
- **Routing:** OpenRouteService

## Project Structure
- `frontend/` – User interface and map.
- `backend/` – APIs, route calculation and safety scoring.

## How to Run

**Backend**
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file inside `backend/`:
```env
ORS_KEY=your_api_key
```

Start the backend:
```bash
python app.py
```

**Frontend**

Open another terminal:
```bash
cd frontend
npm install
npm run dev
```

Open the local URL shown in the terminal.

## Limitations
- Safety scores are estimates, not guarantees.
- Safety data is currently limited to the DLF Cyber City area.
- SOS is only a demo and does not contact emergency services.

## Team
- Srinidhi
- Vignathi
- Tejasri
