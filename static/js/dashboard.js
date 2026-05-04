const money = (n) =>
  new Intl.NumberFormat(undefined, { style: "currency", currency: "USD" }).format(Number(n));

const chartDefaults = {
  color: "#9aa8b6",
  grid: "rgba(255,255,255,0.06)",
};

function baseChartOptions() {
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { labels: { color: chartDefaults.color } },
    },
    scales: {
      x: {
        ticks: { color: chartDefaults.color, maxRotation: 45, minRotation: 0 },
        grid: { color: chartDefaults.grid },
      },
      y: {
        ticks: { color: chartDefaults.color },
        grid: { color: chartDefaults.grid },
      },
    },
  };
}

async function loadJson(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error(`${url} ${res.status}`);
  return res.json();
}

function setKpis(data) {
  document.querySelector('[data-kpi="total_sales"]').textContent = money(data.total_sales);
  document.querySelector('[data-kpi="total_orders"]').textContent = String(data.total_orders);
  document.querySelector('[data-kpi="average_order_value"]').textContent = money(data.average_order_value);
  document.querySelector('[data-kpi="unique_customers"]').textContent = String(data.unique_customers);
}

async function init() {
  const [meta, kpis, byMonth, byCategory, topProducts, daily] = await Promise.all([
    loadJson("/api/meta"),
    loadJson("/api/kpis"),
    loadJson("/api/sales_by_month"),
    loadJson("/api/sales_by_category"),
    loadJson("/api/top_products?limit=10"),
    loadJson("/api/orders_per_day"),
  ]);

  const metaLine = document.getElementById("meta-line");
  if (metaLine) {
    metaLine.textContent = `${meta.rows.toLocaleString()} line items · date span ${meta.date_min} → ${meta.date_max}`;
  }

  setKpis(kpis);

  const ctxMonth = document.getElementById("chart-month");
  new Chart(ctxMonth, {
    type: "line",
    data: {
      labels: byMonth.labels,
      datasets: [
        {
          label: "Sales (USD)",
          data: byMonth.values,
          borderColor: "#3b82f6",
          backgroundColor: "rgba(59,130,246,0.15)",
          fill: true,
          tension: 0.25,
        },
      ],
    },
    options: { ...baseChartOptions(), plugins: { ...baseChartOptions().plugins, legend: { display: false } } },
  });

  const ctxCat = document.getElementById("chart-category");
  new Chart(ctxCat, {
    type: "doughnut",
    data: {
      labels: byCategory.labels,
      datasets: [
        {
          data: byCategory.values,
          backgroundColor: [
            "#3b82f6",
            "#22c55e",
            "#f59e0b",
            "#a855f7",
            "#ef4444",
            "#14b8a6",
            "#eab308",
            "#64748b",
            "#ec4899",
          ],
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "right", labels: { color: chartDefaults.color } } },
    },
  });

  const ctxProd = document.getElementById("chart-products");
  new Chart(ctxProd, {
    type: "bar",
    data: {
      labels: topProducts.labels,
      datasets: [
        {
          label: "Revenue (USD)",
          data: topProducts.revenue,
          backgroundColor: "rgba(34,197,94,0.55)",
          borderColor: "#22c55e",
          borderWidth: 1,
        },
      ],
    },
    options: baseChartOptions(),
  });

  const ctxDaily = document.getElementById("chart-daily");
  new Chart(ctxDaily, {
    type: "bar",
    data: {
      labels: daily.labels,
      datasets: [
        {
          label: "Orders",
          data: daily.orders,
          yAxisID: "y",
          backgroundColor: "rgba(59,130,246,0.45)",
          borderColor: "#3b82f6",
          borderWidth: 1,
        },
        {
          label: "Revenue (USD)",
          data: daily.revenue,
          yAxisID: "y1",
          type: "line",
          borderColor: "#f59e0b",
          backgroundColor: "rgba(245,158,11,0.1)",
          tension: 0.2,
          fill: false,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: { legend: { labels: { color: chartDefaults.color } } },
      scales: {
        x: {
          ticks: { color: chartDefaults.color, maxTicksLimit: 12 },
          grid: { color: chartDefaults.grid },
        },
        y: {
          type: "linear",
          position: "left",
          ticks: { color: chartDefaults.color },
          grid: { color: chartDefaults.grid },
        },
        y1: {
          type: "linear",
          position: "right",
          grid: { drawOnChartArea: false },
          ticks: { color: chartDefaults.color },
        },
      },
    },
  });
}

window.addEventListener("DOMContentLoaded", () => {
  init().catch((err) => {
    console.error(err);
    const el = document.getElementById("meta-line");
    if (el) el.textContent = "Could not load dashboard data. Is the server running and the dataset generated?";
  });
});
