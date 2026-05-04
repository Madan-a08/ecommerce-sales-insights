async function loadMeta() {
  const res = await fetch("/api/meta");
  if (!res.ok) throw new Error("meta");
  return res.json();
}

function setDefaultDates(meta) {
  const start = document.getElementById("start_date");
  const end = document.getElementById("end_date");
  if (!start || !end) return;
  start.value = meta.date_min;
  end.value = meta.date_max;
  const hint = document.getElementById("report-meta");
  if (hint) {
    hint.textContent = `Dataset spans ${meta.date_min} to ${meta.date_max} (${meta.rows.toLocaleString()} rows).`;
  }
}

window.addEventListener("DOMContentLoaded", () => {
  loadMeta()
    .then(setDefaultDates)
    .catch(() => {
      const hint = document.getElementById("report-meta");
      if (hint) hint.textContent = "Could not read dataset metadata.";
    });

  const form = document.getElementById("report-form");
  const status = document.getElementById("report-status");
  const btn = document.getElementById("btn-generate");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const start = document.getElementById("start_date").value;
    const end = document.getElementById("end_date").value;
    const format = document.getElementById("format").value;
    const params = new URLSearchParams({ start_date: start, end_date: end, format });
    btn.disabled = true;
    status.textContent = "Generating…";
    try {
      const res = await fetch(`/api/generate_report?${params.toString()}`);
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        throw new Error(body.error || res.statusText);
      }
      const blob = await res.blob();
      const cd = res.headers.get("Content-Disposition") || "";
      const match = /filename="?([^";]+)"?/i.exec(cd);
      const name = match ? match[1] : `report.${format}`;
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = name;
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
      status.textContent = "Download started.";
    } catch (err) {
      console.error(err);
      status.textContent = err.message || "Report failed.";
    } finally {
      btn.disabled = false;
    }
  });
});
