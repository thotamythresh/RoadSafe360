window.RoadSafeLiveRiskAlerts = (() => {
  const alertRadiusMeters = 500;
  const earthRadiusMeters = 6371000;
  const alertedHotspots = new Set();
  let watchId = null;
  let highRiskHotspots = [];

  function distanceBetweenMeters(latitude1, longitude1, latitude2, longitude2) {
    const radians = value => value * Math.PI / 180;
    const latitudeDelta = radians(latitude2 - latitude1);
    const longitudeDelta = radians(longitude2 - longitude1);
    const haversine = Math.sin(latitudeDelta / 2) ** 2
      + Math.cos(radians(latitude1))
      * Math.cos(radians(latitude2))
      * Math.sin(longitudeDelta / 2) ** 2;
    return 2 * earthRadiusMeters
      * Math.atan2(Math.sqrt(haversine), Math.sqrt(1 - haversine));
  }

  function severityForHotspot(hotspot) {
    const counts = hotspot.severity || {};
    if (Number(counts["4"] || 0) > 0) return 4;
    if (Number(counts["3"] || 0) > 0) return 3;
    return null;
  }

  function stopMonitoring() {
    if (watchId !== null) {
      navigator.geolocation.clearWatch(watchId);
      watchId = null;
    }
    highRiskHotspots = [];
    alertedHotspots.clear();
    const button = document.getElementById("liveRiskToggle");
    if (button) button.textContent = "Enable nearby alerts";
  }

  function checkNearbyHotspots(position) {
    const { latitude, longitude } = position.coords;
    const nearby = highRiskHotspots
      .map(hotspot => ({
        hotspot,
        severity: hotspot.riskSeverity,
        distance: distanceBetweenMeters(
          latitude,
          longitude,
          hotspot.latitude,
          hotspot.longitude
        )
      }))
      .filter(item => item.distance <= alertRadiusMeters)
      .sort((left, right) =>
        right.severity - left.severity || left.distance - right.distance
      );

    for (const hotspot of highRiskHotspots) {
      const distance = distanceBetweenMeters(
        latitude,
        longitude,
        hotspot.latitude,
        hotspot.longitude
      );
      if (distance > alertRadiusMeters * 1.5) {
        alertedHotspots.delete(hotspot.key);
      }
    }

    const status = document.getElementById("liveRiskStatus");
    if (!nearby.length) {
      status.textContent =
        "Location alerts are active. No historical Severity 3 or 4 hotspot is within 500 m.";
      return;
    }

    const closest = nearby[0];
    const distance = Math.round(closest.distance / 10) * 10;
    status.textContent =
      `Within ${distance} m of a historical Severity ${closest.severity} hotspot.`;

    if (alertedHotspots.has(closest.hotspot.key)) return;
    alertedHotspots.add(closest.hotspot.key);
    window.RoadSafeVibrationAlerts?.showHotspotAlert(
      closest.severity,
      closest.distance,
      closest.hotspot
    );
  }

  function handleLocationError(error) {
    const status = document.getElementById("liveRiskStatus");
    if (error.code === 1) {
      stopMonitoring();
      status.textContent =
        "Location permission was denied. Allow location access in your browser to use nearby alerts.";
    } else if (error.code === 3) {
      status.textContent =
        "Location request timed out. Nearby alerts will continue trying.";
    } else {
      status.textContent =
        "Unable to retrieve your location. Check device location settings.";
    }
  }

  async function startMonitoring() {
    const button = document.getElementById("liveRiskToggle");
    const status = document.getElementById("liveRiskStatus");
    if (!navigator.geolocation) {
      status.textContent = "Browser geolocation is not supported.";
      return;
    }

    button.disabled = true;
    status.textContent = "Loading actual accident hotspots...";
    try {
      const data = await RoadSafeAPI.hotspots({});
      if (!data?.available) {
        throw new Error(data?.message || "Historical hotspot data is unavailable.");
      }

      highRiskHotspots = (data.hotspots || [])
        .map(hotspot => ({
          ...hotspot,
          key: `${Number(hotspot.latitude).toFixed(3)},${Number(hotspot.longitude).toFixed(3)}`,
          riskSeverity: severityForHotspot(hotspot)
        }))
        .filter(hotspot => hotspot.riskSeverity !== null);

      if (!highRiskHotspots.length) {
        status.textContent =
          "No Severity 3 or 4 records were found in the returned historical hotspots.";
        return;
      }

      alertedHotspots.clear();
      status.textContent =
        "Requesting location permission. Nearby alerts only run while enabled on this page.";
      watchId = navigator.geolocation.watchPosition(
        checkNearbyHotspots,
        handleLocationError,
        { enableHighAccuracy:true, timeout:15000, maximumAge:10000 }
      );
      button.textContent = "Stop nearby alerts";
    } catch (error) {
      highRiskHotspots = [];
      status.textContent = `Nearby alerts unavailable: ${error.message}`;
    } finally {
      button.disabled = false;
    }
  }

  function toggleMonitoring() {
    if (watchId !== null) {
      stopMonitoring();
      document.getElementById("liveRiskStatus").textContent =
        "Nearby location alerts are off.";
      return;
    }
    void startMonitoring();
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("liveRiskToggle").addEventListener(
      "click",
      toggleMonitoring
    );
  });
  window.addEventListener("pagehide", stopMonitoring);

  return { startMonitoring, stopMonitoring };
})();
