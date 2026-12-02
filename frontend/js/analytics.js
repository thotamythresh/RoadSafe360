window.RoadSafeAnalytics = (() => {
  const charts = {};
  function draw(canvasId, label, values) {
    const canvas = document.getElementById(canvasId);
    if (!canvas || !window.Chart) return;
    if (charts[canvasId]) charts[canvasId].destroy();
    if (!Array.isArray(values) || values.length === 0) {
      charts[canvasId] = null;
      return;
    }
    charts[canvasId] = new Chart(canvas, {
      type:"bar",
      data:{ labels:values.map(item=>item.label), datasets:[{ label,data:values.map(item=>item.value),backgroundColor:"#38bdf8",borderRadius:5 }] },
      options:{ responsive:true,maintainAspectRatio:false,plugins:{legend:{labels:{color:"#edf5ff"}}},scales:{x:{ticks:{color:"#9db0c8"}},y:{ticks:{color:"#9db0c8"},beginAtZero:true}} }
    });
  }
  async function load() {
    const status = document.getElementById("analyticsStatus");
    status.hidden = false;
    status.textContent = "Loading historical data...";
    try {
      const data = await RoadSafeAPI.analytics({
        severity:document.getElementById("filterSeverity").value,
        state:document.getElementById("filterState").value,
        month:document.getElementById("filterMonth").value,
        weather:document.getElementById("filterWeather").value
      });
      status.classList.toggle("error-state", !data.available);
      status.classList.toggle("loading-state", data.available);
      if (!data.available) {
        status.textContent = data.message || "Historical dataset is unavailable.";
        ["severityChart","yearChart","monthChart","hourChart","dayChart","weatherChart","stateChart","roadConditionsChart"].forEach(id=>draw(id,"Accidents",[]));
        return;
      }
      const missing = data.missing_columns?.length
        ? ` Missing columns: ${data.missing_columns.join(", ")}.`
        : "";
      status.textContent = `Showing ${data.total_records} matching records out of ${data.total_dataset_records} total records from ${data.dataset_path}.${missing}`;
      if (!window.Chart) {
        status.textContent += " Chart.js did not load, so charts cannot render.";
        return;
      }
      draw("severityChart","Accidents",data.severity);
      draw("yearChart","Accidents",data.year);
      draw("monthChart","Accidents",data.month);
      draw("hourChart","Accidents",data.hour);
      draw("dayChart","Accidents",data.day);
      draw("weatherChart","Accidents",data.weather);
      draw("stateChart","Accidents",data.state);
      const roadConditions = Object.entries(data.road_conditions || {}).map(([label, values]) => ({
        label,
        value: values.reduce((total, item) =>
          total + (["1", "true", "yes", "y"].includes(String(item.label).toLowerCase()) ? item.value : 0), 0)
      }));
      draw("roadConditionsChart","Accidents with condition",roadConditions);
    } catch (error) {
      status.classList.add("error-state");
      status.textContent = `Cannot load analytics: ${error.message}`;
      ["severityChart","yearChart","monthChart","hourChart","dayChart","weatherChart","stateChart","roadConditionsChart"].forEach(id=>draw(id,"Accidents",[]));
    }
  }
  document.addEventListener("DOMContentLoaded",()=>document.getElementById("applyAnalytics").addEventListener("click",load));
  return { load };
})();
