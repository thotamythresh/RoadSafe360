window.RoadSafeHotspots = (() => {
  let map;
  async function load() {
    const status = document.getElementById("hotspotStatus");
    try {
      const data = await RoadSafeAPI.hotspots({
        severity:document.getElementById("hotspotSeverity").value,
        state:document.getElementById("hotspotState").value
      });
      status.classList.toggle("error-state", !data.available);
      status.classList.toggle("loading-state", data.available);
      status.textContent = data.message;
      if (!window.L) {
        status.classList.add("error-state");
        status.textContent = "Leaflet did not load. Check the browser connection to the map library.";
        return;
      }
      if (!map) {
        map = L.map("hotspotMap").setView([20,0],2);
        L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"&copy; OpenStreetMap contributors"}).addTo(map);
      }
      if (map) {
        map.eachLayer(layer => {
          if (layer instanceof L.Marker || layer instanceof L.CircleMarker) map.removeLayer(layer);
        });
        const bounds = [];
        (data.hotspots || []).forEach(hotspot => {
          bounds.push([hotspot.latitude, hotspot.longitude]);
          const severityText = Object.entries(hotspot.severity || {})
            .map(([severity,count]) => `Severity ${severity}: ${count}`)
            .join("<br>");
          const marker = L.circleMarker([hotspot.latitude,hotspot.longitude],{
            radius:Math.min(18,5 + Math.sqrt(hotspot.count)),
            color:"#38bdf8",
            fillColor:"#3b82f6",
            fillOpacity:.65
          }).addTo(map).bindPopup(
            `<strong>Historical accident hotspot</strong><br>Accidents: ${hotspot.count}<br>${severityText}`
          );
          marker.on("click", () => {
            const detail = document.getElementById("hotspotDetail");
            detail.textContent = `Historical location: ${hotspot.latitude}, ${hotspot.longitude}. Accident records in this aggregated cell: ${hotspot.count}. ${severityText.replace(/<br>/g, " ")}`;
          });
        });
        if (bounds.length) map.fitBounds(bounds, { padding:[20,20], maxZoom:12 });
      }
    } catch (error) {
      status.classList.add("error-state");
      status.textContent = `Cannot load hotspots: ${error.message}`;
    }
  }
  document.addEventListener("DOMContentLoaded",()=>document.getElementById("loadHotspots").addEventListener("click",load));
  return { load, resize:()=>map?.invalidateSize() };
})();
