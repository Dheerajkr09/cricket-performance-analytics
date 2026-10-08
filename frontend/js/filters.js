/**
 * filters.js
 * ----------
 * Populates all filter dropdowns from the /api/filters endpoint and
 * exposes a global `Filters` object other modules can read.
 */

const API = "http://localhost:5000/api";

const Filters = {
  seasons:   [],
  teams:     [],
  roles:     [],
  venues:    [],
  countries: [],
  players:   [],
};

async function loadFilters() {
  try {
    const res  = await fetch(`${API}/filters`);
    const data = await res.json();

    Filters.seasons   = data.seasons   || [];
    Filters.teams     = data.teams     || [];
    Filters.roles     = data.roles     || [];
    Filters.venues    = data.venues    || [];
    Filters.countries = data.countries || [];
    Filters.players   = data.players   || [];

    // ── Global header filters ──────────────────────────────────────
    populateSelect("filterSeason",    Filters.seasons,   v => v,      v => v);
    populateSelect("filterTeam",      Filters.teams,     v => v,      v => v);

    // ── Players section ────────────────────────────────────────────
    populateSelect("filterRole",      Filters.roles,     v => v,      v => v);
    populateSelect("filterCountry",   Filters.countries, v => v,      v => v);

    // ── Matches section ────────────────────────────────────────────
    populateSelect("matchSeasonFilter", Filters.seasons, v => v,      v => v);
    populateSelect("matchTeamFilter",   Filters.teams,   v => v,      v => v);

    // ── Teams section ──────────────────────────────────────────────
    populateSelect("teamSelect",      Filters.teams,     v => v,      v => v);

    // ── Venues section ─────────────────────────────────────────────
    populateSelect("venueSelect",     Filters.venues,
      v => v.venue_id,
      v => `${v.venue_name} — ${v.city}`
    );

    // ── Seasons section ────────────────────────────────────────────
    populateSelect("seasonSelect",    Filters.seasons,   v => v,      v => v);

    // ── Comparison section ─────────────────────────────────────────
    const players = Filters.players;
    populateSelect("compPlayer1", players, p => p.player_id, p => `${p.player_name} (${p.country})`);
    populateSelect("compPlayer2", players, p => p.player_id, p => `${p.player_name} (${p.country})`);

  } catch (err) {
    console.error("Failed to load filters:", err);
  }
}

function populateSelect(id, items, valueFn, labelFn) {
  const el = document.getElementById(id);
  if (!el) return;
  // Keep the placeholder option (index 0)
  const placeholder = el.options[0];
  el.innerHTML = "";
  el.appendChild(placeholder);
  items.forEach(item => {
    const opt = document.createElement("option");
    opt.value       = valueFn(item);
    opt.textContent = labelFn(item);
    el.appendChild(opt);
  });
}
