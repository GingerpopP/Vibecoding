const API = "/api";
let allTransactions = [];
let allBudgets = [];
let activeFilter = "All";
let charts = {};

// ---------- Navigation ----------
document.querySelectorAll(".nav-btn").forEach(btn => {
  btn.addEventListener("click", () => showScreen(btn.dataset.screen));
});

function showScreen(name) {
  document.querySelectorAll(".screen").forEach(s => s.classList.add("hidden"));
  document.getElementById(`screen-${name}`).classList.remove("hidden");
  document.querySelectorAll(".nav-btn").forEach(b => b.classList.toggle("active", b.dataset.screen === name));

  if (name === "dashboard") loadDashboard();
  if (name === "transactions") loadTransactionsList();
  if (name === "budget") loadBudgetScreen();
  if (name === "reports") loadReports();
}

// ---------- API helpers ----------
async function apiGet(path) {
  const res = await fetch(`${API}${path}`);
  if (!res.ok) throw new Error(`GET ${path} failed`);
  return res.json();
}
async function apiPost(path, body) {
  const res = await fetch(`${API}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || `POST ${path} failed`);
  }
  return res.json();
}
async function apiDelete(path) {
  const res = await fetch(`${API}${path}`, { method: "DELETE" });
  if (!res.ok) throw new Error(`DELETE ${path} failed`);
  return res.json();
}

function fmtMoney(n) {
  const sign = n < 0 ? "-" : "";
  return `${sign}$${Math.abs(n).toFixed(2)}`;
}

// ---------- Dashboard ----------
async function loadDashboard() {
  const [summary] = await Promise.all([apiGet("/summary")]);

  document.getElementById("balance-value").textContent = fmtMoney(summary.balance);

  const chipRow = document.getElementById("category-chips");
  chipRow.innerHTML = "";
  const entries = Object.entries(summary.spend_by_category);
  if (entries.length === 0) {
    chipRow.innerHTML = `<span class="chip">No spending yet this month</span>`;
  } else {
    entries.forEach(([cat, amt]) => {
      chipRow.innerHTML += `<span class="chip">${cat} · ${fmtMoney(amt)}</span>`;
    });
  }

  const list = document.getElementById("recent-txn-list");
  list.innerHTML = summary.recent_transactions.length
    ? summary.recent_transactions.map(renderTxnRow).join("")
    : `<p style="color:var(--text-dim)">No transactions yet. Add your first one!</p>`;
}

function renderTxnRow(t) {
  const sign = t.type === "expense" ? "-" : "+";
  return `
    <div class="txn-row">
      <div class="txn-info">
        <div class="merchant">${t.merchant}</div>
        <div class="meta">${t.category} · ${t.txn_date}</div>
      </div>
      <div style="display:flex;align-items:center;">
        <span class="txn-amount ${t.type}">${sign}${fmtMoney(t.amount).replace("-", "")}</span>
        <button class="txn-delete" onclick="deleteTxn('${t.id}')">✕</button>
      </div>
    </div>`;
}

async function deleteTxn(id) {
  await apiDelete(`/transactions/${id}`);
  await refreshAllData();
  loadTransactionsList();
  loadDashboard();
}

// ---------- Add Transaction ----------
document.querySelectorAll(".toggle-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".toggle-btn").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("txn-type").value = btn.dataset.type;
  });
});

document.getElementById("add-txn-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const status = document.getElementById("add-status");
  try {
    await apiPost("/transactions", {
      amount: parseFloat(document.getElementById("txn-amount").value),
      type: document.getElementById("txn-type").value,
      category: document.getElementById("txn-category").value,
      merchant: document.getElementById("txn-merchant").value,
      note: document.getElementById("txn-note").value || null,
      txn_date: document.getElementById("txn-date").value,
    });
    status.textContent = "Saved!";
    e.target.reset();
    document.querySelectorAll(".toggle-btn")[0].click();
    setTimeout(() => (status.textContent = ""), 2000);
  } catch (err) {
    status.textContent = err.message;
    status.style.color = "var(--danger)";
  }
});

// ---------- Transactions list ----------
async function refreshAllData() {
  [allTransactions, allBudgets] = await Promise.all([
    apiGet("/transactions"),
    apiGet("/budgets"),
  ]);
}

function loadTransactionsList() {
  renderFilterChips();
  renderTxnListFiltered();
}

function renderFilterChips() {
  const categories = ["All", ...new Set(allTransactions.map(t => t.category))];
  const row = document.getElementById("filter-chips");
  row.innerHTML = categories.map(c =>
    `<span class="chip ${c === activeFilter ? "active" : ""}" onclick="setFilter('${c}')">${c}</span>`
  ).join("");
}

function setFilter(cat) {
  activeFilter = cat;
  renderFilterChips();
  renderTxnListFiltered();
}

document.getElementById("txn-search").addEventListener("input", renderTxnListFiltered);

function renderTxnListFiltered() {
  const query = document.getElementById("txn-search").value.toLowerCase();
  let filtered = allTransactions;
  if (activeFilter !== "All") filtered = filtered.filter(t => t.category === activeFilter);
  if (query) filtered = filtered.filter(t =>
    t.merchant.toLowerCase().includes(query) || (t.note || "").toLowerCase().includes(query)
  );
  filtered = [...filtered].sort((a, b) => b.txn_date.localeCompare(a.txn_date));

  const list = document.getElementById("all-txn-list");
  list.innerHTML = filtered.length
    ? filtered.map(renderTxnRow).join("")
    : `<p style="color:var(--text-dim)">No matching transactions.</p>`;
}

// ---------- Budget ----------
function loadBudgetScreen() {
  const spendByCategory = {};
  const thisMonth = new Date().toISOString().slice(0, 7);
  allTransactions
    .filter(t => t.type === "expense" && t.txn_date.startsWith(thisMonth))
    .forEach(t => { spendByCategory[t.category] = (spendByCategory[t.category] || 0) + t.amount; });

  const list = document.getElementById("budget-list");
  list.innerHTML = allBudgets.length
    ? allBudgets.map(b => {
        const spent = spendByCategory[b.category] || 0;
        const pct = Math.min(100, (spent / b.monthly_limit) * 100);
        const barClass = pct >= 90 ? "over" : pct >= 70 ? "warn" : "ok";
        const remaining = b.monthly_limit - spent;
        return `
          <div class="budget-card">
            <div class="row"><span>${b.category}</span><span>${fmtMoney(spent)} of ${fmtMoney(b.monthly_limit)}</span></div>
            <div class="budget-bar-bg"><div class="budget-bar-fill ${barClass}" style="width:${pct}%"></div></div>
            <div class="budget-remaining">${remaining >= 0 ? fmtMoney(remaining) + " left" : fmtMoney(Math.abs(remaining)) + " over budget"}</div>
          </div>`;
      }).join("")
    : `<p style="color:var(--text-dim)">No budgets set yet.</p>`;
}

document.getElementById("budget-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  await apiPost("/budgets", {
    category: document.getElementById("budget-category").value,
    monthly_limit: parseFloat(document.getElementById("budget-limit").value),
  });
  await refreshAllData();
  loadBudgetScreen();
  e.target.reset();
});

// ---------- Reports ----------
async function loadReports() {
  const reports = await apiGet("/reports");

  const catEntries = Object.entries(reports.spend_by_category).sort((a, b) => b[1] - a[1]);

  if (charts.category) charts.category.destroy();
  charts.category = new Chart(document.getElementById("chart-category"), {
    type: "doughnut",
    data: {
      labels: catEntries.map(e => e[0]),
      datasets: [{
        data: catEntries.map(e => e[1]),
        backgroundColor: ["#0047ff", "#00c896", "#f5c542", "#ff5c5c", "#8b5cf6", "#f0f4f8"],
        borderWidth: 0,
      }],
    },
    options: { plugins: { legend: { labels: { color: "#f2f3f5" } } } },
  });

  const monthEntries = Object.entries(reports.spend_by_month);
  if (charts.trend) charts.trend.destroy();
  charts.trend = new Chart(document.getElementById("chart-trend"), {
    type: "line",
    data: {
      labels: monthEntries.map(e => e[0]),
      datasets: [{
        label: "Spending",
        data: monthEntries.map(e => e[1]),
        borderColor: "#0047ff",
        backgroundColor: "rgba(0,71,255,0.15)",
        fill: true,
        tension: 0.3,
      }],
    },
    options: {
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: "#9aa0ac" }, grid: { color: "#262a34" } },
        y: { ticks: { color: "#9aa0ac" }, grid: { color: "#262a34" } },
      },
    },
  });

  const top = document.getElementById("top-categories");
  top.innerHTML = `<h3 style="color:var(--text-dim);font-size:0.9rem;">Top Spending Categories</h3>` +
    catEntries.slice(0, 3).map(([cat, amt]) =>
      `<div class="top-cat-row"><span>${cat}</span><span>${fmtMoney(amt)}</span></div>`
    ).join("");
}

// ---------- Init ----------
(async function init() {
  document.getElementById("txn-date").value = new Date().toISOString().slice(0, 10);
  await refreshAllData();
  loadDashboard();
})();
