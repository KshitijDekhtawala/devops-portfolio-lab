# Routewise

Routewise is a small web app for finding the **cheapest sensible** route between India and Canada — balancing fare, trip length, stops, and baggage instead of showing a raw wall of flights.

## What is already included

- A polished search page for India → Canada routes
- Ranking logic that favors lower total journey cost, fewer stops, and included baggage
- Demo mode that works immediately with no API key
- Live mode through Amadeus when you add your credentials
- No build step and no third-party packages

## Run locally

1. Double-click `run-routewise.bat` for the local demo preview.
2. Or, in this folder, run:

   ```bash
   powershell -ExecutionPolicy Bypass -File .\routewise-server.ps1
   ```

3. Open:

   ```text
   http://localhost:3000
   ```

## Turn on live fares

1. Create an Amadeus developer app.
2. Copy `.env.example` to `.env`.
3. Add your credentials:

   ```env
   AMADEUS_API_KEY=your_key_here
   AMADEUS_API_SECRET=your_secret_here
   ```

4. Start the full live app with:

   ```bash
   python app.py
   ```

Without credentials, the app remains fully usable in demo mode.

## Hosting

You can host the full live version on any Python-friendly platform.

- **Render**: this repo already includes `render.yaml`, so you can deploy it with almost no setup.
- **Railway / Fly.io**: deploy the repo, set the start command to `python app.py`, and add the environment variables.
- **A VPS**: install Python, upload the folder, set the environment variables, and run the app behind a reverse proxy.

## Product direction

The best next upgrades are:

1. Flexible-date calendar search
2. Nearby airport expansion
3. Email alerts for fare drops
4. Visa-safe transfer warnings
5. Saved traveler preferences

## Important note

Live flight prices change constantly. The app ranks results well, but the final booking price should always be rechecked before purchase.
