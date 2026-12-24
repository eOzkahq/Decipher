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

function createTextNodeElement(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  el.textContent = text;
  return el;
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
  grid.replaceChildren();

  filtered.forEach((r) => {
    const card = document.createElement("article");
    card.className = "card";

    const top = document.createElement("div");
    top.className = "card-top";
    top.appendChild(createTextNodeElement("span", "tool-pill", r.metadata.tool));

    const risk = r.fixes?.[0]?.risk || "safe";
    top.appendChild(createTextNodeElement("span", "muted", `risk: ${risk}`));
    card.appendChild(top);

    card.appendChild(createTextNodeElement("h3", "", r.diagnosis.title));
    card.appendChild(createTextNodeElement("p", "", r.diagnosis.cause));

    const firstCmd = r.fixes?.[0]?.commands?.[0] || "";
    if (firstCmd) {
      card.appendChild(createTextNodeElement("div", "cmd", `$ ${firstCmd}`));
    }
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

document.getElementById("pg-pattern").addEventListener("input", testPlayground);
document.getElementById("pg-log").addEventListener("input", testPlayground);
init();
