const API_BASE = window.location.origin;

function currentRole() {
  return localStorage.getItem("finance_role") || "Viewer";
}

function setRole(role) {
  localStorage.setItem("finance_role", role);
}

function currentTheme() {
  return localStorage.getItem("finance_theme") || "light";
}

function applyTheme(theme) {
  document.body.setAttribute("data-theme", theme);
  const toggle = document.getElementById("themeToggle");
  if (toggle) {
    toggle.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
  }
}

function setupThemeToggle() {
  applyTheme(currentTheme());
  const toggle = document.getElementById("themeToggle");
  if (!toggle) return;

  toggle.addEventListener("click", () => {
    const nextTheme = currentTheme() === "dark" ? "light" : "dark";
    localStorage.setItem("finance_theme", nextTheme);
    applyTheme(nextTheme);
  });
}

async function apiRequest(path, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    "X-User-Role": currentRole(),
    ...(options.headers || {}),
  };

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (response.status === 204) {
    return null;
  }

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = data.detail || `Request failed with status ${response.status}`;
    throw new Error(detail);
  }

  return data;
}

function formatCurrency(value) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(value || 0);
}

function formatDisplayDate(dateValue) {
  return new Date(dateValue).toLocaleDateString();
}

function setupRoleSelector() {
  const roleSelect = document.getElementById("roleSelect");
  if (!roleSelect) return;

  roleSelect.value = currentRole();
  roleSelect.addEventListener("change", () => {
    setRole(roleSelect.value);
    window.location.reload();
  });
}

function enforceRoleNavigation() {
  if (currentRole() !== "Viewer") return;

  document.querySelectorAll('a[href="/static/records.html"]').forEach((link) => {
    link.style.display = "none";
  });

  if (window.location.pathname.endsWith("/static/records.html")) {
    const recordsBody = document.getElementById("recordsTableBody");
    const errorEl = document.getElementById("recordsError");
    const formSection = document.getElementById("recordFormSection");

    if (formSection) formSection.classList.add("hidden");
    if (recordsBody) recordsBody.innerHTML = "";
    if (errorEl) errorEl.textContent = "Viewer role can only access dashboard insights.";
  }
}

async function loadDashboard() {
  const incomeMetric = document.getElementById("incomeMetric");
  if (!incomeMetric) return;

  const expenseMetric = document.getElementById("expenseMetric");
  const netMetric = document.getElementById("netMetric");
  const recentBody = document.getElementById("recentTableBody");
  const errorEl = document.getElementById("dashboardError");

  try {
    errorEl.textContent = "";
    const [summary, recent] = await Promise.all([
      apiRequest("/dashboard/summary"),
      apiRequest("/dashboard/recent"),
    ]);

    incomeMetric.textContent = formatCurrency(summary.total_income);
    expenseMetric.textContent = formatCurrency(summary.total_expense);
    netMetric.textContent = formatCurrency(summary.net_balance);

    recentBody.innerHTML = "";
    if (!recent.length) {
      recentBody.innerHTML = '<tr><td colspan="5" class="muted">No records found.</td></tr>';
      return;
    }

    for (const row of recent) {
      recentBody.innerHTML += `
        <tr>
          <td>${formatDisplayDate(row.date)}</td>
          <td>${row.type}</td>
          <td>${row.category}</td>
          <td>${formatCurrency(row.amount)}</td>
          <td>${row.description || "-"}</td>
        </tr>
      `;
    }
  } catch (error) {
    errorEl.textContent = error.message;
  }
}

function canManageRecords() {
  return currentRole() === "Admin";
}

async function loadRecords() {
  const recordsBody = document.getElementById("recordsTableBody");
  if (!recordsBody) return;

  const type = document.getElementById("filterType")?.value || "";
  const category = document.getElementById("filterCategory")?.value.trim() || "";
  const errorEl = document.getElementById("recordsError");

  const query = new URLSearchParams();
  if (type) query.set("type", type);
  if (category) query.set("category", category);

  try {
    errorEl.textContent = "";
    const data = await apiRequest(`/records?${query.toString()}`);

    recordsBody.innerHTML = "";
    if (!data.length) {
      recordsBody.innerHTML = '<tr><td colspan="7" class="muted">No records found.</td></tr>';
      return;
    }

    for (const row of data) {
      recordsBody.innerHTML += `
        <tr>
          <td>${row.id}</td>
          <td>${formatDisplayDate(row.date)}</td>
          <td>${row.type}</td>
          <td>${row.category}</td>
          <td>${formatCurrency(row.amount)}</td>
          <td>${row.description || "-"}</td>
          <td>${
            canManageRecords()
              ? `<button class="danger" data-delete-id="${row.id}">Delete</button>`
              : '<span class="muted">Read only</span>'
          }</td>
        </tr>
      `;
    }

    if (canManageRecords()) {
      document.querySelectorAll("[data-delete-id]").forEach((button) => {
        button.addEventListener("click", async () => {
          await deleteRecord(button.getAttribute("data-delete-id"));
        });
      });
    }
  } catch (error) {
    errorEl.textContent = error.message;
  }
}

async function addRecord() {
  const formError = document.getElementById("formError");
  try {
    formError.textContent = "";
    const payload = {
      amount: Number(document.getElementById("amount").value),
      type: document.getElementById("type").value,
      category: document.getElementById("category").value.trim(),
      // HTML input[type="date"] returns an ISO date string (YYYY-MM-DD).
      date: document.getElementById("date").value,
      description: document.getElementById("description").value.trim() || null,
    };

    await apiRequest("/records", {
      method: "POST",
      body: JSON.stringify(payload),
    });

    document.getElementById("amount").value = "";
    document.getElementById("category").value = "";
    document.getElementById("date").value = "";
    document.getElementById("description").value = "";

    await loadRecords();
  } catch (error) {
    formError.textContent = error.message;
  }
}

async function deleteRecord(id) {
  const errorEl = document.getElementById("recordsError");
  try {
    errorEl.textContent = "";
    await apiRequest(`/records/${id}`, { method: "DELETE" });
    await loadRecords();
  } catch (error) {
    errorEl.textContent = error.message;
  }
}

function setupRecordsPage() {
  const recordsBody = document.getElementById("recordsTableBody");
  if (!recordsBody) return;

  if (currentRole() === "Viewer") {
    return;
  }

  const formSection = document.getElementById("recordFormSection");
  if (!canManageRecords()) {
    formSection.classList.add("hidden");
  }

  document.getElementById("applyFilters")?.addEventListener("click", loadRecords);
  document.getElementById("addRecordBtn")?.addEventListener("click", addRecord);

  loadRecords();
}

function init() {
  setupThemeToggle();
  setupRoleSelector();
  enforceRoleNavigation();
  loadDashboard();
  setupRecordsPage();
}

init();
