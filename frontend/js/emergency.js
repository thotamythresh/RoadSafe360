window.RoadSafeEmergency = (() => {
  let map, userMarker, latitude, longitude;
  function resize() { if (map) map.invalidateSize(); }
  function initMap() {
    if (map || !window.L) return;
    map = L.map("emergencyMap").setView([20.5937,78.9629],5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{attribution:"&copy; OpenStreetMap contributors"}).addTo(map);
  }
  async function saveSOSRequest() {
    const status = document.getElementById("locationStatus");
    const hasLocation = latitude !== undefined && longitude !== undefined;
    const locationLink = hasLocation
      ? `https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=16/${latitude}/${longitude}`
      : null;
    try {
      const request = await RoadSafeAPI.createEmergencyRequest({
        latitude: hasLocation ? latitude : null,
        longitude: hasLocation ? longitude : null,
        location_link: locationLink,
      });
      status.textContent = hasLocation
        ? `SOS request #${request.id} saved with your location. This does not dispatch or track an ambulance.`
        : `SOS request #${request.id} saved without GPS coordinates. This does not dispatch or track an ambulance.`;
    } catch (error) {
      status.textContent = `SOS was triggered, but it could not be saved: ${error.message}`;
    }
  }
  function getLocation(isSos = false) {
    const status = document.getElementById("locationStatus");
    if (isSos) {
      latitude = undefined;
      longitude = undefined;
      document.getElementById("shareLocation").disabled = true;
    }
    if (!navigator.geolocation) {
      status.textContent = "Browser geolocation is not supported.";
      if (isSos) void saveSOSRequest();
      return;
    }
    status.textContent = "Requesting location permission...";
    navigator.geolocation.getCurrentPosition(position => {
      latitude = position.coords.latitude;
      longitude = position.coords.longitude;
      status.textContent = `Location ready: ${latitude.toFixed(5)}, ${longitude.toFixed(5)}. It is not sent automatically.`;
      document.getElementById("shareLocation").disabled = false;
      if (isSos) void saveSOSRequest();
      initMap();
      if (!map) {
        status.textContent += " The map could not load.";
        return;
      }
      map.setView([latitude,longitude],14);
      if (userMarker) map.removeLayer(userMarker);
      userMarker = L.marker([latitude,longitude]).addTo(map).bindPopup("Your current location").openPopup();
    }, error => {
      status.textContent = error.code === 1
        ? "Location permission was denied. Allow location access in your browser to continue."
        : error.code === 3
          ? "Location request timed out. Please try again."
          : "Unable to retrieve your location. Check device location settings and try again.";
      if (isSos) void saveSOSRequest();
    }, {enableHighAccuracy:true,timeout:10000,maximumAge:60000});
  }
  async function shareLocation() {
    if (latitude === undefined || longitude === undefined) return;
    const text = `My current location: https://www.openstreetmap.org/?mlat=${latitude}&mlon=${longitude}#map=16/${latitude}/${longitude}`;
    const status = document.getElementById("locationStatus");
    if (navigator.share) {
      try {
        await navigator.share({title:"My location",text});
        status.textContent = "Location shared.";
      } catch (error) {
        status.textContent = error.name === "AbortError"
          ? "Location sharing was cancelled."
          : `Unable to share location: ${error.message}`;
      }
      return;
    }
    if (navigator.clipboard?.writeText) {
      try {
        await navigator.clipboard.writeText(text);
        status.textContent = "Location link copied. You can paste it into a message.";
      } catch (error) {
        status.textContent = `Unable to copy the location link: ${error.message}`;
      }
      return;
    }
    status.textContent = "Location sharing is not supported by this browser.";
  }
  document.addEventListener("DOMContentLoaded",()=>{
    document.getElementById("getLocation").addEventListener("click",getLocation);
    document.getElementById("shareLocation").addEventListener("click",shareLocation);
    document.getElementById("sosButton").addEventListener("click",()=>getLocation(true));
  });
  return { resize, initMap };
})();
