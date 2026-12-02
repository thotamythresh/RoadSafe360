window.RoadSafeVibrationAlerts = (() => {
  const setting = document.getElementById("vibrationEnabled");
  const supportMessage = document.getElementById("vibrationSupport");
  const alertMessage = document.getElementById("vibrationAlertStatus");
  const indicator = document.getElementById("vibrationSeverityIndicator");
  const severityLabel = document.getElementById("vibrationSeverityLabel");
  let lastPredictionKey = null;
  let latestSeverity = null;
  const alertMessages = {
    1: { title:"LOW ACCIDENT RISK", message:"Low accident risk predicted." },
    2: { title:"MODERATE ACCIDENT RISK", message:"Moderate accident risk predicted." },
    3: { title:"HIGH ACCIDENT RISK", message:"High-risk accident conditions predicted. Please proceed with caution." },
    4: { title:"CRITICAL ACCIDENT RISK", message:"Critical accident conditions predicted. Exercise extreme caution and seek emergency assistance if needed." }
  };

  try {
    setting.checked = localStorage.getItem("roadsafe-vibration-enabled") !== "false";
  } catch (error) {
    setting.checked = true;
  }

  function isSupported() {
    return typeof navigator !== "undefined" && typeof navigator.vibrate === "function";
  }

  function refreshSupport() {
    supportMessage.textContent = isSupported()
      ? "Vibration API is available. Actual vibration still depends on browser and device support."
      : "Vibration is not supported in this browser. The on-screen severity indicator remains available.";
  }

  function showSeverity(severity) {
    indicator.textContent = String(severity);
    indicator.className = `severity-indicator severity-${severity}`;
    severityLabel.textContent = `Predicted severity: ${severity}`;
  }

  function showVisualAlert(severity) {
    const panel = document.getElementById("predictionResult");
    const alert = document.createElement("section");
    const content = alertMessages[severity];
    alert.className = `prediction-alert prediction-alert--severity-${severity}`;
    alert.setAttribute("role", severity >= 3 ? "alert" : "status");
    alert.setAttribute("aria-atomic", "true");

    const level = document.createElement("span");
    level.className = "prediction-alert-level";
    level.textContent = `SEVERITY LEVEL ${severity}`;

    const title = document.createElement("h3");
    title.textContent = content.title;

    const message = document.createElement("p");
    message.textContent = content.message;

    const dismiss = document.createElement("button");
    dismiss.className = "prediction-alert-dismiss";
    dismiss.type = "button";
    dismiss.textContent = "Dismiss";
    dismiss.setAttribute("aria-label", "Dismiss severity alert");
    dismiss.addEventListener("click", () => alert.remove());

    panel.querySelector(".prediction-alert")?.remove();
    alert.append(level, title, message, dismiss);
    panel.prepend(alert);
    alert.scrollIntoView({ block:"nearest" });
  }

  function showCriticalPopup(severity, options = {}) {
    if (severity < 3) return;

    document.getElementById("severityAlertPopup")?.remove();
    const previousFocus = document.activeElement;
    const popup = document.createElement("div");
    popup.id = "severityAlertPopup";
    popup.className = `severity-popup severity-popup--${severity}`;
    popup.setAttribute("role", "alertdialog");
    popup.setAttribute("aria-modal", "true");
    popup.setAttribute("aria-labelledby", "severityPopupTitle");
    popup.setAttribute("aria-describedby", "severityPopupMessage");

    const content = document.createElement("div");
    content.className = "severity-popup__content";

    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.classList.add("severity-popup__icon");
    icon.setAttribute("viewBox", "0 0 120 110");
    icon.setAttribute("aria-hidden", "true");
    const triangle = document.createElementNS("http://www.w3.org/2000/svg", "path");
    triangle.setAttribute("d", "M52 9 Q60 -1 68 9 L113 89 Q120 102 105 102 H15 Q0 102 7 89 Z");
    triangle.setAttribute("fill", "#ffdf32");
    triangle.setAttribute("stroke", "#111827");
    triangle.setAttribute("stroke-width", "6");
    triangle.setAttribute("stroke-linejoin", "round");
    icon.appendChild(triangle);
    const exclamation = document.createElementNS("http://www.w3.org/2000/svg", "path");
    exclamation.setAttribute("d", "M60 34 V68 M60 82 V83");
    exclamation.setAttribute("stroke", "#111827");
    exclamation.setAttribute("stroke-width", "9");
    exclamation.setAttribute("stroke-linecap", "round");
    icon.appendChild(exclamation);

    const level = document.createElement("p");
    level.className = "severity-popup__level";
    level.textContent = `SEVERITY LEVEL ${severity}`;

    const title = document.createElement("h2");
    title.id = "severityPopupTitle";
    title.textContent = options.title || alertMessages[severity].title;

    const message = document.createElement("p");
    message.id = "severityPopupMessage";
    message.className = "severity-popup__message";
    message.textContent = options.summary || (severity === 3
      ? "High accident risk predicted. Please proceed with caution."
      : "Critical accident risk predicted. Exercise extreme caution.");

    const details = document.createElement("p");
    details.className = "severity-popup__details";
    details.hidden = true;
    details.textContent = options.details || alertMessages[severity].message;

    const actions = document.createElement("div");
    actions.className = "severity-popup__actions";
    const readMore = document.createElement("button");
    readMore.className = "severity-popup__read-more";
    readMore.type = "button";
    readMore.textContent = "Read more";
    readMore.setAttribute("aria-expanded", "false");
    readMore.addEventListener("click", () => {
      details.hidden = !details.hidden;
      readMore.textContent = details.hidden ? "Read more" : "Read less";
      readMore.setAttribute("aria-expanded", String(!details.hidden));
    });

    const close = document.createElement("button");
    close.className = "severity-popup__close";
    close.type = "button";
    close.textContent = "OK";
    close.addEventListener("click", () => {
      popup.remove();
      if (previousFocus?.isConnected && !previousFocus.disabled) {
        previousFocus.focus();
      }
    });
    popup.addEventListener("keydown", event => {
      if (event.key === "Escape") {
        event.preventDefault();
        close.click();
      } else if (event.key === "Tab") {
        const focusable = [readMore, close];
        const first = focusable[0];
        const last = focusable[focusable.length - 1];
        if (event.shiftKey && document.activeElement === first) {
          event.preventDefault();
          last.focus();
        } else if (!event.shiftKey && document.activeElement === last) {
          event.preventDefault();
          first.focus();
        }
      }
    });

    actions.append(readMore, close);
    content.append(icon, level, title, message, details, actions);
    popup.appendChild(content);
    document.body.appendChild(popup);
    close.focus();
  }

  function showHotspotAlert(severity, distanceMeters, hotspot) {
    if (![3, 4].includes(severity)) return;
    const distance = Math.max(1, Math.round(distanceMeters / 10) * 10);
    const counts = hotspot.severity || {};
    showCriticalPopup(severity, {
      title: severity === 4
        ? "CRITICAL ACCIDENT HOTSPOT NEARBY"
        : "HIGH ACCIDENT HOTSPOT NEARBY",
      summary: `You are about ${distance} m from a historical hotspot with Severity ${severity} accident records.`,
      details: `This location contains ${hotspot.count} historical accident records, including ${Number(counts["3"] || 0)} Severity 3 and ${Number(counts["4"] || 0)} Severity 4 records. This is historical risk information, not a live report of an accident.`,
    });
  }

  function handlePrediction(severity, features) {
    const numericSeverity = Number(severity);
    if (![1, 2, 3, 4].includes(numericSeverity)) {
      return;
    }

    showSeverity(numericSeverity);
    showVisualAlert(numericSeverity);
    showCriticalPopup(numericSeverity);
    latestSeverity = numericSeverity;

    const predictionKey = JSON.stringify({ severity: numericSeverity, features });
    const isRepeat = predictionKey === lastPredictionKey;
    lastPredictionKey = predictionKey;

    if (numericSeverity <= 2) {
      alertMessage.textContent = "No vibration for severity 1 or 2.";
      return;
    }
    if (!setting.checked) {
      alertMessage.textContent = "Vibration alerts are disabled. The severity is shown above.";
      return;
    }
    if (!isSupported()) {
      alertMessage.textContent = "Vibration is unsupported here. The severity is shown above.";
      return;
    }
    if (isRepeat) {
      alertMessage.textContent = "This prediction was already handled; vibration will not repeat.";
      return;
    }

    try {
      const pattern = numericSeverity === 4 ? [300, 150, 300] : 300;
      const started = navigator.vibrate(pattern);
      alertMessage.textContent = started
        ? numericSeverity === 4
          ? "Severity 4 alert: double vibration requested."
          : "Severity 3 alert: vibration requested."
        : "The browser or device did not start vibration. The severity is shown above.";
    } catch (error) {
      alertMessage.textContent = "Vibration could not be started. The severity is shown above.";
    }
  }

  setting.addEventListener("change", () => {
    try {
      localStorage.setItem("roadsafe-vibration-enabled", String(setting.checked));
    } catch (error) {
      // The toggle still applies for this page session when storage is unavailable.
    }
    alertMessage.textContent = latestSeverity === null
      ? `Vibration alerts ${setting.checked ? "enabled" : "disabled"} for future predictions.`
      : `Vibration alerts ${setting.checked ? "enabled" : "disabled"} for future predictions. The previous prediction will not be replayed.`;
  });

  refreshSupport();
  return { handlePrediction, refreshSupport, showHotspotAlert };
})();
