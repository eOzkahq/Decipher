let allRules = [];

async function init() {
  const res = await fetch("./rules.json");
  allRules = await res.json();

  const tools = [...new Set(allRules.map((r) => r.metadata.tool))].sort();
  const select = document.getElementById("tool-filter");
  tools.forEach((t) => {
    const opt = document.createElement("option");
    opt.value = t;
    opt.textContent = t;
    select.appendChild(opt);
  });

  document.getElementById("search-input").addEventListener("input", render);
  select.addEventListener("change", render);
  render();
}

function render() {
  const query = document.getElementById("search-input").value.trim().toLowerCase();
  const tool = document.getElementById("tool-filter").value;

  const filtered = allRules.filter((r) => {
    if (tool !== "all" && r.metadata.tool !== tool) return false;
    if (!query) return true;
    const haystack = [
      r.id,
      r.metadata.tool,
      r.diagnosis.title,
      r.diagnosis.cause,
      ...(r.match?.patterns || []),
    ]
      .join(" ")
      .toLowerCase();
    return haystack.includes(query);
  });

  document.getElementById("rule-count").textContent = `${filtered.length} of ${allRules.length} rule(s)`;
  const grid = document.getElementById("rules-grid");
  grid.innerHTML = "";

  filtered.forEach((r) => {
    const card = document.createElement("article");
    card.className = "card";
    const firstCmd = r.fixes?.[0]?.commands?.[0] || "";
    const risk = r.fixes?.[0]?.risk || "safe";
    card.innerHTML = `
      <div class="card-top">
        <span class="tool-pill">${escapeHtml(r.metadata.tool)}</span>
        <span class="muted">risk: ${escapeHtml(risk)}</span>
      </div>
      <h3>${escapeHtml(r.diagnosis.title)}</h3>
      <p>${escapeHtml(r.diagnosis.cause)}</p>
      ${firstCmd ? `<div class="cmd">$ ${escapeHtml(firstCmd)}</div>` : ""}
    `;
    grid.appendChild(card);
  });
}

function testPlayground() {
  const pat = document.getElementById("pg-pattern").value;
  const log = document.getElementById("pg-log").value.slice(0, 8000);
  const status = document.getElementById("pg-result");

  if (!pat || !log) {
    status.className = "pg-status muted";
    status.textContent = "Enter a pattern and log to test.";
    return;
  }
  try {
    const re = new RegExp(pat);
    const m = re.exec(log);
    if (m) {
      status.className = "pg-status pg-match";
      status.textContent = `Matched: "${m[0]}"`;
    } else {
      status.className = "pg-status pg-miss";
      status.textContent = "No match found in the provided log.";
    }
  } catch (err) {
    status.className = "pg-status pg-miss";
    status.textContent = `Invalid regex: ${err.message}`;
  }
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

document.getElementById("pg-pattern").addEventListener("input", testPlayground);
document.getElementById("pg-log").addEventListener("input", testPlayground);
init();
