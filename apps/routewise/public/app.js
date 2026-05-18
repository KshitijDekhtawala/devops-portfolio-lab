const origin = document.querySelector("#origin");
const destination = document.querySelector("#destination");
const departureDate = document.querySelector("#departureDate");
const adults = document.querySelector("#adults");
const checkedBag = document.querySelector("#checkedBag");
const form = document.querySelector("#search-form");
const swap = document.querySelector("#swap");
const results = document.querySelector("#results");
const resultsTitle = document.querySelector("#results-title");
const modePill = document.querySelector("#mode-pill");

const fallbackAirports = {
  india: [
    { code: "DEL", city: "Delhi" },
    { code: "BOM", city: "Mumbai" },
    { code: "BLR", city: "Bengaluru" },
    { code: "HYD", city: "Hyderabad" },
    { code: "MAA", city: "Chennai" },
    { code: "AMD", city: "Ahmedabad" }
  ],
  canada: [
    { code: "YYZ", city: "Toronto" },
    { code: "YVR", city: "Vancouver" },
    { code: "YUL", city: "Montreal" },
    { code: "YYC", city: "Calgary" },
    { code: "YEG", city: "Edmonton" }
  ]
};

const fallbackResults = [
  {
    airline: "Turkish Airlines",
    price: 987,
    currency: "CAD",
    durationLabel: "26h 45m",
    stops: 1,
    baggageIncluded: true,
    warning: null,
    segments: [{ from: "DEL", to: "IST" }, { from: "IST", to: "YVR" }]
  },
  {
    airline: "Qatar Airways",
    price: 1096,
    currency: "CAD",
    durationLabel: "23h 35m",
    stops: 1,
    baggageIncluded: true,
    warning: null,
    segments: [{ from: "DEL", to: "DOH" }, { from: "DOH", to: "YUL" }]
  },
  {
    airline: "Lufthansa",
    price: 1019,
    currency: "CAD",
    durationLabel: "26h 0m",
    stops: 2,
    baggageIncluded: false,
    warning: "Checked bag may cost extra",
    segments: [{ from: "BOM", to: "MUC" }, { from: "MUC", to: "FRA" }, { from: "FRA", to: "YYZ" }]
  }
];

const today = new Date();
today.setDate(today.getDate() + 14);
departureDate.value = today.toISOString().slice(0, 10);
let direction = "india-to-canada";

function airportLabel(airport) {
  return `${airport.city} (${airport.code})`;
}

function fillSelect(select, airports, defaultCode) {
  select.innerHTML = airports
    .map((airport) => `<option value="${airport.code}">${airportLabel(airport)}</option>`)
    .join("");
  select.value = defaultCode;
}

function segmentLabel(segment) {
  return `${segment.from} → ${segment.to}`;
}

function renderResults(items, mode) {
  modePill.textContent = mode === "live" ? "Live fares" : "Demo fares";
  resultsTitle.textContent = items.length ? `${items.length} strong options found` : "No routes found";

  if (!items.length) {
    results.innerHTML = `<div class="empty">No matching routes yet. Try another city pair or date.</div>`;
    return;
  }

  results.innerHTML = items
    .map(
      (item, index) => `
        <article class="card">
          <div>
            <div class="route-top">
              <h3>${index === 0 ? "Best overall · " : ""}${item.airline}</h3>
              <span class="tag">${item.stops === 0 ? "Nonstop" : `${item.stops} stop${item.stops > 1 ? "s" : ""}`}</span>
              <span class="tag">${item.baggageIncluded ? "Bag included" : "Bag extra"}</span>
            </div>
            <div class="meta">
              <span>${item.durationLabel}</span>
              ${item.warning ? `<span class="warning">${item.warning}</span>` : ""}
            </div>
            <div class="segments">
              ${item.segments.map((segment) => `<span>${segmentLabel(segment)}</span>`).join("<span>•</span>")}
            </div>
          </div>
          <div class="price">
            <strong>${item.currency} ${Math.round(item.price).toLocaleString()}</strong>
            <span>ranked for value</span>
          </div>
        </article>
      `
    )
    .join("");
}

function currentFallbackResults() {
  if (direction === "india-to-canada") return fallbackResults;
  return fallbackResults.map((item) => ({
    ...item,
    segments: [...item.segments].reverse().map((segment) => ({
      from: segment.to,
      to: segment.from
    }))
  }));
}

async function loadAirports() {
  let airports = fallbackAirports;
  try {
    const response = await fetch("/api/airports");
    airports = await response.json();
  } catch (error) {
    modePill.textContent = "Demo preview";
  }
  hydrateRouteSelects(airports);
}

function hydrateRouteSelects(airports) {
  if (direction === "india-to-canada") {
    fillSelect(origin, airports.india, "DEL");
    fillSelect(destination, airports.canada, "YYZ");
  } else {
    fillSelect(origin, airports.canada, "YYZ");
    fillSelect(destination, airports.india, "DEL");
  }
}

async function search() {
  modePill.textContent = "Searching…";
  resultsTitle.textContent = "Looking across routes";
  results.innerHTML = `<div class="empty">Comparing fares, stops, and baggage...</div>`;

  const params = new URLSearchParams({
    origin: origin.value,
    destination: destination.value,
    departureDate: departureDate.value,
    adults: adults.value,
    checkedBag: checkedBag.checked
  });

  try {
    const response = await fetch(`/api/search?${params.toString()}`);
    const payload = await response.json();

    if (!response.ok) {
      modePill.textContent = "Unavailable";
      resultsTitle.textContent = "Search could not complete";
      results.innerHTML = `<div class="empty">${payload.error || "Something went wrong."}</div>`;
      return;
    }

    renderResults(payload.results, payload.mode);
  } catch (error) {
    renderResults(currentFallbackResults(), "demo");
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  await search();
});

swap.addEventListener("click", async () => {
  direction = direction === "india-to-canada" ? "canada-to-india" : "india-to-canada";
  await loadAirports();
  await search();
});

loadAirports().then(search);
