/**
 * dashboard.js
 * ------------
 * Main application logic.  Handles navigation, data fetching, and
 * populating all sections/charts/tables.
 */

// ── State ──────────────────────────────────────────────────────────────────
const State = {
  activeSeason: "",
  activeTeam:   "",
  matchPage:    1,
  sortKey:      "total_runs",
  sortAsc:      false,
};

// ── Boot ────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", async () => {
  await loadFilters();
  attachNavigation();
  attachGlobalFilterListeners();
  attachSectionListeners();

  // Load overview as default active section
  loadSection("overview");
});

// ── Navigation ──────────────────────────────────────────────────────────────
function attachNavigation() {
  const navItems = document.querySelectorAll(".nav-item");
  navItems.forEach(item => {
    item.addEventListener("click", e => {
      e.preventDefault();
      const section = item.dataset.section;
      navItems.forEach(n => n.classList.remove("active"));
      item.classList.add("active");
      document.querySelectorAll(".section").forEach(s => s.classList.remove("active"));
      const el = document.getElementById(`sec-${section}`);
      if (el) el.classList.add("active");
      document.getElementById("pageTitle").textContent = item.textContent.trim().replace(/^\S+\s*/, "");
      loadSection(section);
    });
  });

  // Sidebar toggle for mobile
  document.getElementById("sidebarToggle").addEventListener("click", () => {
    document.getElementById("sidebar").classList.toggle("open");
  });
}

function attachGlobalFilterListeners() {
  ["filterSeason", "filterTeam"].forEach(id => {
    document.getElementById(id).addEventListener("change", () => {
      State.activeSeason = document.getElementById("filterSeason").value;
      State.activeTeam   = document.getElementById("filterTeam").value;
      // Reload the current active section
      const active = document.querySelector(".nav-item.active");
      if (active) loadSection(active.dataset.section);
    });
  });
}

function attachSectionListeners() {
  // Players section
  ["playerSearch", "filterRole", "filterCountry"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("input", loadPlayers);
  });

  // Matches section
  ["matchSeasonFilter", "matchTeamFilter", "matchResultFilter"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("change", () => { State.matchPage = 1; loadMatches(); });
  });

  // Teams detail
  document.getElementById("teamSelect").addEventListener("change", e => {
    if (e.target.value) loadTeamDetail(e.target.value);
    else document.getElementById("teamDetail").classList.add("hidden");
  });

  // Venues detail
  document.getElementById("venueSelect").addEventListener("change", e => {
    if (e.target.value) loadVenueDetail(e.target.value);
    else document.getElementById("venueDetail").classList.add("hidden");
  });

  // Seasons detail
  document.getElementById("seasonSelect").addEventListener("change", e => {
    if (e.target.value) loadSeasonDetail(parseInt(e.target.value));
    else document.getElementById("seasonDetail").classList.add("hidden");
  });

  // Comparison
  document.getElementById("btnCompare").addEventListener("click", loadComparison);

  // Table header sorting
  document.querySelectorAll("th[data-sort]").forEach(th => {
    th.addEventListener("click", () => {
      const key = th.dataset.sort;
      if (State.sortKey === key) State.sortAsc = !State.sortAsc;
      else { State.sortKey = key; State.sortAsc = true; }
      loadPlayers();
    });
  });
}

// ── Section loader dispatcher ────────────────────────────────────────────────
function loadSection(name) {
  switch (name) {
    case "overview":   loadOverview();  break;
    case "players":    loadPlayers();   break;
    case "comparison": break;  // driven by button click
    case "teams":      loadTeams();     break;
    case "matches":    loadMatches();   break;
    case "venues":     loadVenues();    break;
    case "seasons":    loadSeasons();   break;
    case "insights":   loadInsights();  break;
  }
}

// ── OVERVIEW ─────────────────────────────────────────────────────────────────
async function loadOverview() {
  const [summary, topBat, topBowl, teamStats, seasons, toss] = await Promise.all([
    fetchJSON(`${API}/summary`),
    fetchJSON(`${API}/top-batsmen?limit=10${seasonParam()}${teamParam()}`),
    fetchJSON(`${API}/top-bowlers?limit=10${seasonParam()}${teamParam()}`),
    fetchJSON(`${API}/teams`),
    fetchJSON(`${API}/seasons`),
    fetchJSON(`${API}/toss-analysis`),
  ]);

  // KPI cards
  setEl("kpiMatches",  fmt(summary.total_matches));
  setEl("kpiPlayers",  fmt(summary.total_players));
  setEl("kpiTeams",    fmt(summary.total_teams));
  setEl("kpiRuns",     fmt(summary.total_runs));
  setEl("kpiWickets",  fmt(summary.total_wickets));
  setEl("kpiSeasons",  fmt(summary.seasons));

  // Top batsmen
  hbarChart("chartTopBatsmen",
    topBat.map(p => p.player_name),
    topBat.map(p => p.total_runs),
    "Total Runs", "#3b82f6"
  );

  // Top bowlers
  hbarChart("chartTopBowlers",
    topBowl.map(p => p.player_name),
    topBowl.map(p => p.total_wickets),
    "Wickets", "#ef4444"
  );

  // Team wins vs losses
  stackedBarChart("chartTeamWins",
    teamStats.map(t => t.team_name),
    [
      { label: "Wins",   data: teamStats.map(t => t.wins)   },
      { label: "Losses", data: teamStats.map(t => t.losses) },
    ]
  );

  // Win percentage doughnut
  doughnutChart("chartWinPct",
    teamStats.map(t => t.team_name),
    teamStats.map(t => t.win_percentage)
  );

  // Season trends
  lineChart("chartSeasonTrends",
    seasons.map(s => s.season),
    [
      { label: "Total Runs",    data: seasons.map(s => s.total_runs)    },
      { label: "Total Wickets", data: seasons.map(s => s.total_wickets) },
    ]
  );

  // Toss analysis
  vbarChart("chartToss",
    ["Toss Winner Won %", "Bat First Win %", "Field First Win %"],
    [{
      label: "Win %",
      data: [toss.toss_win_pct, toss.bat_first_win_pct, toss.field_first_win_pct],
    }],
    { plugins: { legend: { display: false } }, scales: { y: { max: 100 } } }
  );
}

// ── PLAYERS ───────────────────────────────────────────────────────────────────
async function loadPlayers() {
  const search  = document.getElementById("playerSearch").value;
  const role    = document.getElementById("filterRole").value;
  const country = document.getElementById("filterCountry").value;

  const params = new URLSearchParams();
  if (search)  params.append("search",  search);
  if (role)    params.append("role",    role);
  if (country) params.append("country", country);

  let players = await fetchJSON(`${API}/players?${params}`);

  // Client-side sort
  players.sort((a, b) => {
    const av = a[State.sortKey] ?? 0;
    const bv = b[State.sortKey] ?? 0;
    const res = typeof av === "string" ? av.localeCompare(bv) : av - bv;
    return State.sortAsc ? res : -res;
  });

  // Scatter: batting average vs strike rate
  const batters = players.filter(p => p.batting_average > 0 && p.strike_rate > 0);
  const roleGroups = {};
  batters.forEach(p => {
    if (!roleGroups[p.role]) roleGroups[p.role] = [];
    roleGroups[p.role].push({ x: p.batting_average, y: p.strike_rate, label: p.player_name });
  });
  scatterChart(
    "chartBatScatter",
    Object.entries(roleGroups).map(([role, pts]) => ({ label: role, data: pts })),
    "Batting Average", "Strike Rate"
  );

  // Table
  const tbody = document.getElementById("playerTableBody");
  tbody.innerHTML = players.map(p => `
    <tr>
      <td>${p.player_name}</td>
      <td>${p.country}</td>
      <td>${p.role}</td>
      <td class="num">${p.matches_played || 0}</td>
      <td class="num">${p.total_runs || 0}</td>
      <td class="num">${(p.batting_average || 0).toFixed(2)}</td>
      <td class="num">${(p.strike_rate || 0).toFixed(2)}</td>
      <td class="num">${p.fifties || 0}</td>
      <td class="num">${p.hundreds || 0}</td>
      <td class="num">${p.total_wickets || 0}</td>
      <td class="num">${p.bowling_average ? p.bowling_average.toFixed(2) : "-"}</td>
      <td class="num">${p.economy_rate ? p.economy_rate.toFixed(2) : "-"}</td>
    </tr>`
  ).join("");
}

// ── COMPARISON ────────────────────────────────────────────────────────────────
async function loadComparison() {
  const p1 = document.getElementById("compPlayer1").value;
  const p2 = document.getElementById("compPlayer2").value;
  if (!p1 || !p2 || p1 === p2) {
    alert("Please select two different players.");
    return;
  }

  const players = await fetchJSON(`${API}/player-comparison?player1=${p1}&player2=${p2}`);
  if (!players || players.length < 2) {
    alert("Could not load player data.");
    return;
  }

  document.getElementById("comparisonResult").classList.remove("hidden");
  const [a, b] = players;

  // Stat cards
  document.getElementById("compCards").innerHTML = [a, b].map(p => `
    <div class="comp-card">
      <h4>${p.player_name} <small style="color:var(--muted);font-weight:400">${p.country} · ${p.role}</small></h4>
      ${compStat("Matches",         p.matches_played)}
      ${compStat("Total Runs",      p.total_runs)}
      ${compStat("Batting Avg",     (p.batting_average||0).toFixed(2))}
      ${compStat("Strike Rate",     (p.strike_rate||0).toFixed(2))}
      ${compStat("50s / 100s",      `${p.fifties} / ${p.hundreds}`)}
      ${compStat("Wickets",         p.total_wickets)}
      ${compStat("Bowling Avg",     p.bowling_average ? p.bowling_average.toFixed(2) : "-")}
      ${compStat("Economy",         p.economy_rate ? p.economy_rate.toFixed(2) : "-")}
      ${compStat("Best Bowling",    p.best_bowling || "-")}
      ${compStat("Highest Score",   p.high_score || 0)}
    </div>`
  ).join("");

  // Batting bar comparison
  const batLabels = ["Runs", "Avg × 10", "SR / 10", "50s", "100s"];
  vbarChart("chartCompBatting", batLabels, [
    { label: a.player_name, data: [a.total_runs, a.batting_average * 10, a.strike_rate / 10, a.fifties * 10, a.hundreds * 10] },
    { label: b.player_name, data: [b.total_runs, b.batting_average * 10, b.strike_rate / 10, b.fifties * 10, b.hundreds * 10] },
  ]);

  // Bowling bar comparison
  const bowlLabels = ["Wickets", "Avg (inv)", "Economy (inv)"];
  const safeInv = v => v > 0 ? Math.round(100 / v) : 0;
  vbarChart("chartCompBowling", bowlLabels, [
    { label: a.player_name, data: [a.total_wickets * 5, safeInv(a.bowling_average), safeInv(a.economy_rate)] },
    { label: b.player_name, data: [b.total_wickets * 5, safeInv(b.bowling_average), safeInv(b.economy_rate)] },
  ]);

  // Radar
  const norm = (v, mx) => mx > 0 ? Math.round((v / mx) * 100) : 0;
  const mx = {
    runs: Math.max(a.total_runs, b.total_runs, 1),
    avg:  Math.max(a.batting_average, b.batting_average, 1),
    sr:   Math.max(a.strike_rate, b.strike_rate, 1),
    wkts: Math.max(a.total_wickets, b.total_wickets, 1),
  };
  radarChart("chartCompRadar",
    ["Runs", "Batting Avg", "Strike Rate", "Wickets", "50s", "100s"],
    [
      { label: a.player_name, data: [
          norm(a.total_runs, mx.runs), norm(a.batting_average, mx.avg),
          norm(a.strike_rate, mx.sr), norm(a.total_wickets, mx.wkts),
          a.fifties * 10, a.hundreds * 20,
        ]
      },
      { label: b.player_name, data: [
          norm(b.total_runs, mx.runs), norm(b.batting_average, mx.avg),
          norm(b.strike_rate, mx.sr), norm(b.total_wickets, mx.wkts),
          b.fifties * 10, b.hundreds * 20,
        ]
      },
    ]
  );
}

function compStat(label, value) {
  return `<div class="comp-stat"><span>${label}</span><span class="comp-stat-val">${value}</span></div>`;
}

// ── TEAMS ─────────────────────────────────────────────────────────────────────
async function loadTeams() {
  const teams = await fetchJSON(`${API}/teams`);
  const tbody = document.getElementById("teamTableBody");
  tbody.innerHTML = teams.map(t => `
    <tr>
      <td>${t.team_name}</td>
      <td class="num">${t.matches_played}</td>
      <td class="num">${t.wins}</td>
      <td class="num">${t.losses}</td>
      <td class="num">${t.win_percentage}%</td>
      <td class="num">${fmt(t.runs_scored)}</td>
      <td class="num">${t.wickets_taken}</td>
    </tr>`
  ).join("");
}

async function loadTeamDetail(teamName) {
  const data = await fetchJSON(`${API}/teams/${encodeURIComponent(teamName)}`);
  document.getElementById("teamDetail").classList.remove("hidden");

  document.getElementById("teamKpis").innerHTML = `
    ${kpiCardHtml("📅", data.matches_played, "Matches")}
    ${kpiCardHtml("✅", data.wins, "Wins")}
    ${kpiCardHtml("❌", data.losses, "Losses")}
    ${kpiCardHtml("%", data.win_percentage + "%", "Win %")}
    ${kpiCardHtml("🏏", fmt(data.runs_scored), "Runs")}
    ${kpiCardHtml("🎯", data.wickets_taken, "Wickets")}
  `;

  lineChart("chartTeamSeason",
    data.season_performance.map(s => s.season),
    [
      { label: "Wins",   data: data.season_performance.map(s => s.wins)   },
      { label: "Losses", data: data.season_performance.map(s => s.losses) },
    ]
  );

  doughnutChart("chartTeamWL",
    ["Wins", "Losses"],
    [data.wins, data.losses]
  );

  hbarChart("chartTeamBat",
    data.top_batsmen.map(p => p.player_name),
    data.top_batsmen.map(p => p.runs),
    "Runs", COLORS[0]
  );

  hbarChart("chartTeamBowl",
    data.top_bowlers.map(p => p.player_name),
    data.top_bowlers.map(p => p.wickets),
    "Wickets", COLORS[3]
  );
}

// ── MATCHES ───────────────────────────────────────────────────────────────────
async function loadMatches() {
  const season = document.getElementById("matchSeasonFilter").value;
  const team   = document.getElementById("matchTeamFilter").value;
  const result = document.getElementById("matchResultFilter").value;

  const params = new URLSearchParams({ page: State.matchPage, per_page: 20 });
  if (season) params.append("season", season);
  if (team)   params.append("team",   team);
  if (result) params.append("result", result);

  const [data, pom, allSeasons] = await Promise.all([
    fetchJSON(`${API}/matches?${params}`),
    fetchJSON(`${API}/player-of-match-stats?limit=10`),
    fetchJSON(`${API}/seasons`),
  ]);

  // Matches per season chart
  vbarChart("chartMatchesBySeason",
    allSeasons.map(s => s.season),
    [{ label: "Matches", data: allSeasons.map(s => s.matches_played) }],
    { plugins: { legend: { display: false } } }
  );

  // Player of the Match
  hbarChart("chartPOM",
    pom.map(p => p.player_name),
    pom.map(p => p.awards),
    "Awards", COLORS[4]
  );

  // Match table
  const tbody = document.getElementById("matchTableBody");
  tbody.innerHTML = data.matches.map(m => `
    <tr>
      <td>${m.date ? m.date.substring(0, 10) : "-"}</td>
      <td>${m.season}</td>
      <td>${m.team1} vs ${m.team2}</td>
      <td>${m.venue_name}, ${m.city}</td>
      <td><strong>${m.match_winner || "N/A"}</strong></td>
      <td class="num">${m.margin}</td>
      <td>${m.result_type || "-"}</td>
      <td>${m.player_of_match || "-"}</td>
    </tr>`
  ).join("");

  // Pagination
  const totalPages = Math.ceil(data.total / data.per_page);
  renderPagination("matchPagination", State.matchPage, totalPages, page => {
    State.matchPage = page;
    loadMatches();
  });
}

// ── VENUES ────────────────────────────────────────────────────────────────────
async function loadVenues() {
  const venues = await fetchJSON(`${API}/venue-analysis`);

  // Avg score chart (top 8)
  const top = venues.slice(0, 8);
  vbarChart("chartVenueAvgScore",
    top.map(v => v.venue_name.split(" ").slice(0, 2).join(" ")),
    [
      { label: "1st Innings Avg", data: top.map(v => v.avg_first_innings)  },
      { label: "2nd Innings Avg", data: top.map(v => v.avg_second_innings) },
    ]
  );

  // Venue table
  const tbody = document.getElementById("venueTableBody");
  tbody.innerHTML = venues.map(v => `
    <tr>
      <td>${v.venue_name}</td>
      <td>${v.city}</td>
      <td>${v.country}</td>
      <td class="num">${v.matches_played}</td>
      <td class="num">${v.avg_first_innings}</td>
      <td class="num">${v.avg_second_innings}</td>
      <td class="num">${v.highest_score}</td>
      <td class="num">${v.lowest_score}</td>
    </tr>`
  ).join("");
}

async function loadVenueDetail(venueId) {
  const data = await fetchJSON(`${API}/venues/${venueId}`);
  document.getElementById("venueDetail").classList.remove("hidden");

  document.getElementById("venueKpis").innerHTML = `
    ${kpiCardHtml("🏟", data.venue_name, "Venue")}
    ${kpiCardHtml("📍", data.city, "City")}
    ${kpiCardHtml("📅", data.matches_played, "Matches")}
    ${kpiCardHtml("🏏", data.avg_first_innings, "Avg 1st Inn")}
    ${kpiCardHtml("🏏", data.avg_second_innings, "Avg 2nd Inn")}
    ${kpiCardHtml("⬆️", data.highest_score, "Highest Score")}
  `;

  hbarChart("chartVenueTeamWins",
    data.team_wins.map(t => t.team),
    data.team_wins.map(t => t.wins),
    "Wins", COLORS[2]
  );

  vbarChart("chartVenueInnings",
    ["1st Innings", "2nd Innings"],
    [{
      label: "Avg Score",
      data: [data.avg_first_innings, data.avg_second_innings],
    }],
    { plugins: { legend: { display: false } } }
  );
}

// ── SEASONS ───────────────────────────────────────────────────────────────────
async function loadSeasons() {
  const seasons = await fetchJSON(`${API}/seasons`);

  // Overview line chart
  lineChart("chartSeasonOverview",
    seasons.map(s => s.season),
    [
      { label: "Matches",  data: seasons.map(s => s.matches_played) },
      { label: "Avg Score",data: seasons.map(s => s.avg_score)      },
    ]
  );

  // Season table
  const tbody = document.getElementById("seasonTableBody");
  tbody.innerHTML = seasons.map(s => `
    <tr>
      <td>${s.season}</td>
      <td class="num">${s.matches_played}</td>
      <td class="num">${fmt(s.total_runs)}</td>
      <td class="num">${s.total_wickets}</td>
      <td class="num">${s.avg_score}</td>
      <td>${s.champion || "-"}</td>
      <td>${s.top_run_scorer || "-"}</td>
      <td>${s.top_wicket_taker || "-"}</td>
    </tr>`
  ).join("");
}

async function loadSeasonDetail(season) {
  const data = await fetchJSON(`${API}/seasons/${season}`);
  document.getElementById("seasonDetail").classList.remove("hidden");

  document.getElementById("seasonKpis").innerHTML = `
    ${kpiCardHtml("📆", data.season, "Season")}
    ${kpiCardHtml("📅", data.matches_played, "Matches")}
    ${kpiCardHtml("🏏", fmt(data.total_runs), "Total Runs")}
    ${kpiCardHtml("🎯", data.total_wickets, "Wickets")}
    ${kpiCardHtml("🏆", data.champion || "-", "Champion")}
    ${kpiCardHtml("⭐", data.top_run_scorer || "-", "Top Scorer")}
  `;

  hbarChart("chartSeasonBat",
    data.top_batsmen.map(p => p.player_name),
    data.top_batsmen.map(p => p.runs),
    "Runs", COLORS[0]
  );

  hbarChart("chartSeasonBowl",
    data.top_bowlers.map(p => p.player_name),
    data.top_bowlers.map(p => p.wickets),
    "Wickets", COLORS[3]
  );
}

// ── INSIGHTS ──────────────────────────────────────────────────────────────────
async function loadInsights() {
  const insights = await fetchJSON(`${API}/insights`);
  const container = document.getElementById("insightsList");
  container.innerHTML = insights.map(i => `
    <div class="insight-card ${i.category}">
      <span class="insight-badge">${i.category}</span>
      <p class="insight-text">${i.insight}</p>
    </div>`
  ).join("");
}

// ── Utilities ─────────────────────────────────────────────────────────────────
async function fetchJSON(url) {
  try {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return await res.json();
  } catch (err) {
    console.error("Fetch error:", url, err);
    return {};
  }
}

function setEl(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

function fmt(n) {
  if (n == null) return "0";
  return Number(n).toLocaleString();
}

function seasonParam() {
  return State.activeSeason ? `&season=${State.activeSeason}` : "";
}

function teamParam() {
  return State.activeTeam ? `&team=${encodeURIComponent(State.activeTeam)}` : "";
}

function kpiCardHtml(icon, value, label) {
  return `
    <div class="kpi-card">
      <span class="kpi-icon">${icon}</span>
      <div>
        <div class="kpi-value" style="font-size:1.1rem">${value}</div>
        <div class="kpi-label">${label}</div>
      </div>
    </div>`;
}

function renderPagination(containerId, current, total, onClick) {
  const el = document.getElementById(containerId);
  if (!el) return;
  let html = "";
  for (let i = 1; i <= total; i++) {
    html += `<button class="page-btn${i === current ? " active" : ""}" data-page="${i}">${i}</button>`;
  }
  el.innerHTML = html;
  el.querySelectorAll(".page-btn").forEach(btn => {
    btn.addEventListener("click", () => onClick(parseInt(btn.dataset.page)));
  });
}
