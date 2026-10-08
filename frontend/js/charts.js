/**
 * charts.js
 * ---------
 * Chart factory helpers.  All charts use Chart.js 4.x.
 * Each function accepts a canvas element id and data, destroys any
 * previous chart on that element, then creates a fresh one.
 */

const COLORS = [
  "#3b82f6", "#10b981", "#f59e0b", "#ef4444",
  "#a78bfa", "#f472b6", "#34d399", "#fb923c",
  "#60a5fa", "#fbbf24",
];

const chartInstances = {};

function destroyChart(id) {
  if (chartInstances[id]) {
    chartInstances[id].destroy();
    delete chartInstances[id];
  }
}

function makeChart(id, config) {
  destroyChart(id);
  const ctx = document.getElementById(id);
  if (!ctx) return;
  chartInstances[id] = new Chart(ctx, config);
  return chartInstances[id];
}

const DARK_DEFAULTS = {
  plugins: {
    legend: { labels: { color: "#8892a4", boxWidth: 12 } },
    tooltip: {
      backgroundColor: "#1a1d27",
      borderColor: "#2d3048",
      borderWidth: 1,
      titleColor: "#e2e8f0",
      bodyColor: "#8892a4",
    },
  },
  scales: {
    x: { ticks: { color: "#8892a4" }, grid: { color: "#2d3048" } },
    y: { ticks: { color: "#8892a4" }, grid: { color: "#2d3048" } },
  },
};

function mergeDeep(target, source) {
  for (const k of Object.keys(source)) {
    if (source[k] && typeof source[k] === "object" && !Array.isArray(source[k])) {
      if (!target[k]) target[k] = {};
      mergeDeep(target[k], source[k]);
    } else {
      target[k] = source[k];
    }
  }
  return target;
}

function darkOptions(overrides = {}) {
  return mergeDeep(JSON.parse(JSON.stringify(DARK_DEFAULTS)), overrides);
}

/* ── Horizontal bar ─────────────────────────────────────────────── */
function hbarChart(id, labels, data, label, color) {
  return makeChart(id, {
    type: "bar",
    data: {
      labels,
      datasets: [{ label, data, backgroundColor: color || COLORS[0], borderRadius: 4 }],
    },
    options: darkOptions({
      indexAxis: "y",
      plugins: { legend: { display: false } },
      scales: { y: { ticks: { color: "#e2e8f0", font: { size: 11 } } } },
    }),
  });
}

/* ── Vertical bar ───────────────────────────────────────────────── */
function vbarChart(id, labels, datasets, options = {}) {
  const ds = datasets.map((d, i) => ({
    backgroundColor: COLORS[i % COLORS.length],
    borderRadius: 4,
    ...d,
  }));
  return makeChart(id, {
    type: "bar",
    data: { labels, datasets: ds },
    options: darkOptions(options),
  });
}

/* ── Stacked bar ────────────────────────────────────────────────── */
function stackedBarChart(id, labels, datasets) {
  const ds = datasets.map((d, i) => ({
    backgroundColor: COLORS[i % COLORS.length],
    borderRadius: 0,
    ...d,
  }));
  return makeChart(id, {
    type: "bar",
    data: { labels, datasets: ds },
    options: darkOptions({ scales: { x: { stacked: true }, y: { stacked: true } } }),
  });
}

/* ── Line chart ─────────────────────────────────────────────────── */
function lineChart(id, labels, datasets, options = {}) {
  const ds = datasets.map((d, i) => ({
    borderColor: COLORS[i % COLORS.length],
    backgroundColor: COLORS[i % COLORS.length] + "22",
    fill: false,
    tension: 0.35,
    pointRadius: 4,
    ...d,
  }));
  return makeChart(id, {
    type: "line",
    data: { labels, datasets: ds },
    options: darkOptions(options),
  });
}

/* ── Doughnut chart ─────────────────────────────────────────────── */
function doughnutChart(id, labels, data, options = {}) {
  return makeChart(id, {
    type: "doughnut",
    data: {
      labels,
      datasets: [{
        data,
        backgroundColor: COLORS.slice(0, labels.length),
        borderColor: "#0f1117",
        borderWidth: 2,
      }],
    },
    options: darkOptions({
      plugins: { legend: { position: "right" } },
      ...options,
    }),
  });
}

/* ── Scatter chart ──────────────────────────────────────────────── */
function scatterChart(id, datasets, xLabel, yLabel) {
  const ds = datasets.map((d, i) => ({
    backgroundColor: COLORS[i % COLORS.length] + "bb",
    pointRadius: 5,
    ...d,
  }));
  return makeChart(id, {
    type: "scatter",
    data: { datasets: ds },
    options: darkOptions({
      scales: {
        x: { title: { display: true, text: xLabel, color: "#8892a4" } },
        y: { title: { display: true, text: yLabel, color: "#8892a4" } },
      },
    }),
  });
}

/* ── Radar chart ────────────────────────────────────────────────── */
function radarChart(id, labels, datasets) {
  const ds = datasets.map((d, i) => ({
    borderColor: COLORS[i % COLORS.length],
    backgroundColor: COLORS[i % COLORS.length] + "33",
    pointRadius: 3,
    ...d,
  }));
  return makeChart(id, {
    type: "radar",
    data: { labels, datasets: ds },
    options: {
      plugins: {
        legend: { labels: { color: "#8892a4" } },
        tooltip: { backgroundColor: "#1a1d27", borderColor: "#2d3048", borderWidth: 1 },
      },
      scales: {
        r: {
          ticks: { color: "#8892a4", backdropColor: "transparent" },
          grid: { color: "#2d3048" },
          pointLabels: { color: "#e2e8f0", font: { size: 11 } },
          suggestedMin: 0,
        },
      },
    },
  });
}
