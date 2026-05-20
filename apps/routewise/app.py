import json
import os
import time
from datetime import datetime, timedelta
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

PORT = int(os.environ.get("PORT", "3000"))
BASE_DIR = Path(__file__).parent
PUBLIC_DIR = BASE_DIR / "public"
AMADEUS_API_KEY = os.environ.get("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.environ.get("AMADEUS_API_SECRET")
AMADEUS_BASE_URL = os.environ.get("AMADEUS_BASE_URL", "https://test.api.amadeus.com")

AIRPORTS = {
    "india": [
        {"code": "DEL", "city": "Delhi", "name": "Indira Gandhi International"},
        {"code": "BOM", "city": "Mumbai", "name": "Chhatrapati Shivaji Maharaj International"},
        {"code": "BLR", "city": "Bengaluru", "name": "Kempegowda International"},
        {"code": "HYD", "city": "Hyderabad", "name": "Rajiv Gandhi International"},
        {"code": "MAA", "city": "Chennai", "name": "Chennai International"},
        {"code": "AMD", "city": "Ahmedabad", "name": "Sardar Vallabhbhai Patel International"},
    ],
    "canada": [
        {"code": "YYZ", "city": "Toronto", "name": "Toronto Pearson International"},
        {"code": "YVR", "city": "Vancouver", "name": "Vancouver International"},
        {"code": "YUL", "city": "Montreal", "name": "Montréal–Trudeau International"},
        {"code": "YYC", "city": "Calgary", "name": "Calgary International"},
        {"code": "YEG", "city": "Edmonton", "name": "Edmonton International"},
    ],
}

DEMO_OFFERS = [
    {
        "id": "demo-1",
        "airline": "Air India + Air Canada",
        "price": 1184,
        "currency": "CAD",
        "durationMinutes": 1260,
        "stops": 1,
        "baggageIncluded": True,
        "segments": [{"from": "DEL", "to": "FRA"}, {"from": "FRA", "to": "YYZ"}],
    },
    {
        "id": "demo-2",
        "airline": "Qatar Airways",
        "price": 1096,
        "currency": "CAD",
        "durationMinutes": 1415,
        "stops": 1,
        "baggageIncluded": True,
        "segments": [{"from": "DEL", "to": "DOH"}, {"from": "DOH", "to": "YUL"}],
    },
    {
        "id": "demo-3",
        "airline": "Lufthansa",
        "price": 1019,
        "currency": "CAD",
        "durationMinutes": 1560,
        "stops": 2,
        "baggageIncluded": False,
        "segments": [
            {"from": "BOM", "to": "MUC"},
            {"from": "MUC", "to": "FRA"},
            {"from": "FRA", "to": "YYZ"},
        ],
    },
    {
        "id": "demo-4",
        "airline": "Emirates",
        "price": 1128,
        "currency": "CAD",
        "durationMinutes": 1335,
        "stops": 1,
        "baggageIncluded": True,
        "segments": [{"from": "HYD", "to": "DXB"}, {"from": "DXB", "to": "YYZ"}],
    },
    {
        "id": "demo-5",
        "airline": "Turkish Airlines",
        "price": 987,
        "currency": "CAD",
        "durationMinutes": 1605,
        "stops": 1,
        "baggageIncluded": True,
        "segments": [{"from": "DEL", "to": "IST"}, {"from": "IST", "to": "YVR"}],
    },
]

TOKEN_CACHE = {"token": None, "expires_at": 0}


def json_response(handler, payload, status=200):
    body = json.dumps(payload).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def duration_label(minutes):
    return f"{minutes // 60}h {minutes % 60}m"


def score_offer(offer, checked_bag):
    baggage_penalty = 120 if checked_bag and not offer["baggageIncluded"] else 0
    stop_penalty = offer["stops"] * 90
    time_penalty = max(0, offer["durationMinutes"] - 1200) * 0.18
    return offer["price"] + baggage_penalty + stop_penalty + time_penalty


def normalize_demo_offers(checked_bag):
    items = []
    for offer in DEMO_OFFERS:
        item = dict(offer)
        item["durationLabel"] = duration_label(item["durationMinutes"])
        item["score"] = score_offer(item, checked_bag)
        item["warning"] = (
            "Longer trip with multiple connections"
            if item["stops"] >= 2
            else "Checked bag may cost extra"
            if not item["baggageIncluded"]
            else None
        )
        items.append(item)
    return sorted(items, key=lambda item: item["score"])


def get_token():
    if not AMADEUS_API_KEY or not AMADEUS_API_SECRET:
        return None
    if TOKEN_CACHE["token"] and TOKEN_CACHE["expires_at"] > time.time() + 60:
        return TOKEN_CACHE["token"]

    body = urlencode(
        {
            "grant_type": "client_credentials",
            "client_id": AMADEUS_API_KEY,
            "client_secret": AMADEUS_API_SECRET,
        }
    ).encode("utf-8")
    request = Request(
        f"{AMADEUS_BASE_URL}/v1/security/oauth2/token",
        data=body,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        method="POST",
    )
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    TOKEN_CACHE["token"] = payload["access_token"]
    TOKEN_CACHE["expires_at"] = time.time() + int(payload["expires_in"])
    return TOKEN_CACHE["token"]


def parse_duration(value):
    hours = minutes = 0
    value = value.replace("PT", "")
    if "H" in value:
        hours, value = value.split("H")
        hours = int(hours)
    if "M" in value:
        minutes = int(value.replace("M", ""))
    return hours * 60 + minutes


def search_live_offers(params):
    token = get_token()
    query = urlencode(
        {
            "originLocationCode": params["origin"],
            "destinationLocationCode": params["destination"],
            "departureDate": params["departureDate"],
            "adults": params["adults"],
            "currencyCode": "CAD",
            "max": "20",
        }
    )
    request = Request(
        f"{AMADEUS_BASE_URL}/v2/shopping/flight-offers?{query}",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def simplify_live_offers(payload, checked_bag):
    items = []
    for offer in payload.get("data", []):
        itinerary = (offer.get("itineraries") or [{}])[0]
        segments = itinerary.get("segments") or []
        duration_minutes = parse_duration(itinerary.get("duration", "PT0M"))
        item = {
            "id": offer.get("id"),
            "airline": " + ".join(
                dict.fromkeys(segment.get("carrierCode", "") for segment in segments if segment.get("carrierCode"))
            )
            or "Airline",
            "price": float((offer.get("price") or {}).get("grandTotal") or (offer.get("price") or {}).get("total") or 0),
            "currency": (offer.get("price") or {}).get("currency", "CAD"),
            "durationMinutes": duration_minutes,
            "stops": max(0, len(segments) - 1),
            "baggageIncluded": False,
            "segments": [
                {"from": segment["departure"]["iataCode"], "to": segment["arrival"]["iataCode"]}
                for segment in segments
            ],
        }
        item["durationLabel"] = duration_label(item["durationMinutes"])
        item["score"] = score_offer(item, checked_bag)
        item["warning"] = (
            "Longer trip with multiple connections"
            if item["stops"] >= 2
            else "Checked bag may cost extra"
            if not item["baggageIncluded"]
            else None
        )
        items.append(item)
    return sorted(items, key=lambda item: item["score"])


class RoutewiseHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        raw_path = urlparse(path).path
        if raw_path == "/":
            raw_path = "/index.html"
        return str(PUBLIC_DIR / raw_path.lstrip("/"))

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            return json_response(
                self,
                {
                    "status": "ok",
                    "service": "routewise",
                    "mode": "live" if AMADEUS_API_KEY and AMADEUS_API_SECRET else "demo",
                },
            )

        if parsed.path == "/api/airports":
            return json_response(self, AIRPORTS)

        if parsed.path == "/api/search":
            query = parse_qs(parsed.query)
            params = {
                "origin": query.get("origin", ["DEL"])[0],
                "destination": query.get("destination", ["YYZ"])[0],
                "departureDate": query.get(
                    "departureDate",
                    [(datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d")],
                )[0],
                "adults": query.get("adults", ["1"])[0],
            }
            checked_bag = query.get("checkedBag", ["true"])[0] != "false"
            try:
                if AMADEUS_API_KEY and AMADEUS_API_SECRET:
                    payload = search_live_offers(params)
                    return json_response(self, {"mode": "live", "results": simplify_live_offers(payload, checked_bag)})
                return json_response(self, {"mode": "demo", "results": normalize_demo_offers(checked_bag)})
            except Exception as error:
                return json_response(
                    self,
                    {"mode": "error", "error": "Could not fetch live fares right now.", "detail": str(error)},
                    status=502,
                )

        return super().do_GET()


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), RoutewiseHandler)
    print(f"Routewise is running on http://localhost:{PORT}")
    server.serve_forever()
