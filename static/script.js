let trendChart = null;
let forecastChart = null;

/* ---------------- COUNTRY → REGION MAP ---------------- */
const regions = {
  India: ["Tamil Nadu", "Kerala", "Maharashtra"],
  Brazil: ["Sao Paulo", "Rio de Janeiro"],
  Thailand: ["Bangkok", "Chiang Mai"],
  Philippines: ["Manila", "Cebu"]
};

/* ---------------- LOAD REGIONS ---------------- */
function loadRegions() {
  const country = document.getElementById("country").value;
  const regionSelect = document.getElementById("region");

  regionSelect.innerHTML = "";

  regions[country].forEach(region => {
    const opt = document.createElement("option");
    opt.value = region;
    opt.textContent = region;
    regionSelect.appendChild(opt);
  });

  loadData();
}

/* ---------------- LOAD HISTORICAL DATA ---------------- */
async function loadData() {
  const country = document.getElementById("country").value;
  const region = document.getElementById("region").value;

  const res = await fetch(
    `/api/data?country=${encodeURIComponent(country)}&region=${encodeURIComponent(region)}`
  );
  const data = await res.json();

  if (!data.cases || data.cases.length === 0) {
    alert("No historical data available for this region");
    return;
  }

  const cases = data.cases;

  /* -------- KPIs -------- */
  document.getElementById("totalCases").innerText =
    cases.reduce((a, b) => a + b, 0);

  document.getElementById("avgCases").innerText =
    (cases.reduce((a, b) => a + b, 0) / cases.length).toFixed(2);

  document.getElementById("maxCases").innerText =
    Math.max(...cases);

  /* -------- Risk Level -------- */
  const last = cases[cases.length - 1];
  const riskEl = document.getElementById("riskLevel");

  if (last > 50) {
    riskEl.innerText = "High";
    riskEl.className = "high";
  } else if (last > 20) {
    riskEl.innerText = "Medium";
    riskEl.className = "medium";
  } else {
    riskEl.innerText = "Low";
    riskEl.className = "low";
  }

  /* -------- Trend Chart -------- */
  if (trendChart) trendChart.destroy();

  trendChart = new Chart(document.getElementById("trendChart"), {
    type: "line",
    data: {
      labels: data.dates,
      datasets: [{
        label: "Dengue Cases",
        data: cases,
        borderColor: "red",
        backgroundColor: "rgba(255,0,0,0.15)",
        fill: true,
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { labels: { color: "white" } }
      },
      scales: {
        x: { ticks: { color: "white" } },
        y: { ticks: { color: "white" } }
      }
    }
  });

  /* -------- TABLE -------- */
  const tbody = document.querySelector("#dataTable tbody");
  tbody.innerHTML = "";

  data.dates.forEach((d, i) => {
    tbody.innerHTML += `
      <tr>
        <td>${d}</td>
        <td>${cases[i]}</td>
        <td>${data.temperature[i]}</td>
        <td>${data.rainfall[i]}</td>
        <td>${data.humidity[i]}</td>
      </tr>
    `;
  });
}

/* ---------------- PREDICTION ---------------- */
async function predict() {
  const country = document.getElementById("country").value;
  const region = document.getElementById("region").value;

  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ country, region })
  });

  const forecast = await res.json();

  console.log("Forecast values:", forecast);

  if (!forecast || forecast.length === 0) {
    alert("Prediction model not available for this region");
    return;
  }

  if (forecastChart) forecastChart.destroy();

  forecastChart = new Chart(document.getElementById("forecastChart"), {
    type: "line",
    data: {
      labels: forecast.map((_, i) => `Week ${i + 1}`),
      datasets: [{
        label: "Predicted Dengue Cases",
        data: forecast,
        borderColor: "cyan",
        backgroundColor: "rgba(0,255,255,0.2)",
        fill: true,
        tension: 0.4
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { labels: { color: "white" } }
      },
      scales: {
        x: { ticks: { color: "white" } },
        y: { ticks: { color: "white" } }
      }
    }
  });
}

/* ---------------- INITIAL LOAD ---------------- */
loadRegions();
