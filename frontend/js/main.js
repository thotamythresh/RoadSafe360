const sectionTitles = {
  overview:"Overview",
  prediction:"Accident Prediction",
  hotspots:"Road Risk Analysis",
  emergency:"Ambulance Assistance",
  analytics:"Analytics Dashboard",
  "vibration-alerts":"Severity-Based Vibration Alerts"
};

const loadedSections = new Set();

function setActiveSection(sectionId) {
  document.querySelectorAll(".nav-item").forEach(item => {
    item.classList.toggle("active", item.dataset.section === sectionId);
  });
  document.getElementById("pageTitle").textContent = sectionTitles[sectionId];
}

function loadSectionData(sectionId) {
  if (loadedSections.has(sectionId)) return;
  if (sectionId === "prediction") window.RoadSafePrediction?.loadSample();
  if (sectionId === "analytics") window.RoadSafeAnalytics?.load();
  if (sectionId === "hotspots") window.RoadSafeHotspots?.load();
  if (sectionId === "vibration-alerts") window.RoadSafeVibrationAlerts?.refreshSupport();
  if (sectionId === "emergency") setTimeout(() => window.RoadSafeEmergency?.resize(), 100);
  loadedSections.add(sectionId);
}

function showSection(sectionId) {
  const section = document.getElementById(sectionId);
  if (!section) return;
  setActiveSection(sectionId);
  loadSectionData(sectionId);
  section.scrollIntoView({ behavior:"smooth", block:"start" });
  document.getElementById("sidebar").classList.remove("open");
  document.getElementById("drawerOverlay").classList.remove("open");
}

function observeSections() {
  if (!("IntersectionObserver" in window)) return;
  const observer = new IntersectionObserver(entries => {
    const visible = entries
      .filter(entry => entry.isIntersecting)
      .sort((left, right) =>
        Math.abs(left.boundingClientRect.top) - Math.abs(right.boundingClientRect.top)
      );
    if (!visible.length) return;
    const sectionId = visible[0].target.id;
    setActiveSection(sectionId);
    loadSectionData(sectionId);
  }, {
    rootMargin:"-20% 0px -65% 0px",
    threshold:0
  });
  document.querySelectorAll(".page-section").forEach(section => observer.observe(section));
}

async function checkHealth() {
  const pill = document.getElementById("healthStatus");
  pill.className = "health-pill";
  pill.querySelector("span:last-child").textContent = "Checking connection";
  try {
    const result = await RoadSafeAPI.health();
    pill.className = "health-pill online";
    pill.querySelector("span:last-child").textContent = result.model_loaded
      ? "Connected"
      : "Connected (model unavailable)";
  } catch (error) {
    pill.className = "health-pill offline";
    pill.querySelector("span:last-child").textContent = "Disconnected";
  }
}

async function loadDashboard() {
  const loading = document.getElementById("dashboardLoading");
  const error = document.getElementById("dashboardError");
  try {
    const data = await RoadSafeAPI.dashboard();
    if (data.available === false) {
      error.hidden = false;
      error.textContent = data.message;
    } else {
      document.getElementById("totalRecords").textContent = data.total_records ?? "Not available";
      document.getElementById("severitySummary").textContent =
        data.severity_distribution?.length
          ? data.severity_distribution.map(item => `${item.label}: ${item.value}`).join(" · ")
          : "Not available";
      document.getElementById("weatherSummary").textContent =
        data.weather?.length
          ? `${data.weather[0].label}: ${data.weather[0].value} records`
          : "Not available";
      const latestYear = data.years?.[data.years.length - 1];
      const busiestState = data.state?.[0];
      document.getElementById("timeSummary").textContent = [
        latestYear ? `Latest year ${latestYear.label}: ${latestYear.value}` : null,
        busiestState ? `Top state ${busiestState.label}: ${busiestState.value}` : null
      ].filter(Boolean).join(" · ") || "Not available";
      if (data.missing_columns?.length) {
        error.hidden = false;
        error.textContent = `Dataset loaded from ${data.dataset_path}, but some fields are unavailable: ${data.missing_columns.join(", ")}.`;
      }
    }
  } catch (reason) {
    error.hidden = false;
    error.textContent = `Cannot load dashboard: ${reason.message}`;
  } finally { loading.hidden = true; }
}

document.querySelectorAll(".nav-item").forEach(item => item.addEventListener("click", () => showSection(item.dataset.section)));
document.querySelectorAll("[data-go]").forEach(button => button.addEventListener("click", () => showSection(button.dataset.go)));
document.getElementById("menuButton").addEventListener("click", () => { document.getElementById("sidebar").classList.add("open"); document.getElementById("drawerOverlay").classList.add("open"); });
document.getElementById("drawerClose").addEventListener("click", () => { document.getElementById("sidebar").classList.remove("open"); document.getElementById("drawerOverlay").classList.remove("open"); });
document.getElementById("drawerOverlay").addEventListener("click", () => { document.getElementById("sidebar").classList.remove("open"); document.getElementById("drawerOverlay").classList.remove("open"); });

window.addEventListener("DOMContentLoaded", () => {
  if (window.lucide) lucide.createIcons();
  observeSections();
  checkHealth();
  loadDashboard();
  loadSectionData("prediction");
  loadSectionData("analytics");
});
