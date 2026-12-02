window.RoadSafePrediction = (() => {
  const sampleStorageKey = "roadsafe-last-prediction-sample";
  const featureNames = ["Month","Day","Hour","DayOfWeek","IsWeekend","IsRushHour","IsNight","Start_Lat","Start_Lng","State","Timezone","Temperature(F)","Wind_Chill(F)","Humidity(%)","Pressure(in)","Visibility(mi)","Wind_Direction","Wind_Speed(mph)","Precipitation(in)","Weather_Condition","Amenity","Bump","Crossing","Give_Way","Junction","No_Exit","Railway","Roundabout","Station","Stop","Traffic_Calming","Traffic_Signal","Turning_Loop","Sunrise_Sunset","Civil_Twilight","Nautical_Twilight","Astronomical_Twilight"];
  let sampleFeatures = null;
  let sampleLoadPromise = null;
  const stateOptions = ["AL","AR","AZ","CA","CO","CT","DC","DE","FL","GA","IA","ID","IL","IN","KS","KY","LA","MA","MD","ME","MI","MN","MO","MS","MT","NC","ND","NE","NH","NJ","NM","NV","NY","OH","OK","OR","PA","RI","SC","SD","TN","TX","UT","VA","VT","WA","WI","WV","WY"];
  const monthOptions = ["January","February","March","April","May","June","July","August","September","October","November","December"]
    .map((label, index) => ({ value:String(index + 1), label }));
  const windDirectionOptions = ["CALM","N","NNE","NE","ENE","E","ESE","SE","SSE","S","SSW","SW","WSW","W","WNW","NW","NNW","VAR"]
    .map(value => ({ value, label:value === "CALM" ? "Calm" : value === "VAR" ? "Variable" : value }));
  const simplifiedFeatures = [
    { name:"State", label:"State", type:"select", options:stateOptions.map(value => ({ value, label:value })), numeric:false, help:"Choose the state where the accident conditions apply." },
    { name:"Month", label:"Month", type:"select", options:monthOptions, numeric:true, min:1, max:12, help:"Select the local month." },
    { name:"Hour", label:"Hour (24-hour clock)", type:"number", min:0, max:23, step:1, numeric:true, help:"Enter a local hour from 0 to 23." },
    { name:"Pressure(in)", label:"Air pressure (inHg)", type:"number", min:0, max:58.63, step:"any", numeric:true, help:"Observed dataset range: 0 to 58.63 inHg." },
    { name:"Temperature(F)", label:"Temperature (F)", type:"number", min:-45, max:207, step:"any", numeric:true, help:"Observed dataset range: -45 F to 207 F." },
    { name:"Wind_Direction", label:"Wind direction", type:"select", options:windDirectionOptions, numeric:false, help:"Choose the recorded compass direction." },
  ];

  function buildFields() {
    const container = document.getElementById("predictionFields");
    const note = document.createElement("p");
    note.className = "prediction-form-note";
    note.textContent = "A real accident record is loaded when this section opens. Editing the six visible values keeps the remaining conditions from that same record.";
    container.appendChild(note);

    const groups = [
      ["Location and time", simplifiedFeatures.slice(0, 3)],
      ["Weather and road conditions", simplifiedFeatures.slice(3)]
    ];
    for (const [title, features] of groups) {
      const section = document.createElement("div");
      section.className = "form-section";
      section.innerHTML = `<h3>${title}</h3><div class="field-grid"></div>`;
      const grid = section.querySelector(".field-grid");
      features.forEach(feature => grid.appendChild(createField(feature)));
      container.appendChild(section);
    }
  }

  function createField(feature) {
    const label = document.createElement("label");
    const inputId = `prediction-${feature.name.replace(/[^a-z0-9]+/gi, "-")}`;
    label.htmlFor = inputId;
    const labelText = document.createElement("span");
    labelText.textContent = feature.label;
    label.appendChild(labelText);

    const input = feature.type === "select"
      ? document.createElement("select")
      : document.createElement("input");
    input.id = inputId;
    input.name = feature.name;
    input.required = true;
    if (feature.type === "select") {
      addOption(input, "", "Choose an option");
      feature.options.forEach(option => addOption(input, option.value, option.label));
    } else {
      input.type = feature.type;
      input.step = String(feature.step);
      input.placeholder = feature.step === 1
        ? `${feature.min}-${feature.max}`
        : feature.label;
    }
    if (feature.min !== undefined) input.min = String(feature.min);
    if (feature.max !== undefined) input.max = String(feature.max);
    input.title = feature.help;
    label.appendChild(input);

    const help = document.createElement("small");
    help.className = "field-help";
    help.textContent = feature.help;
    label.appendChild(help);
    return label;
  }

  function addOption(select, value, label) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = label;
    select.appendChild(option);
  }

  function collectValues() {
    const features = sampleFeatures
      ? { ...sampleFeatures }
      : Object.fromEntries(featureNames.map(name => [name, null]));
    for (const feature of simplifiedFeatures) {
      const input = document.querySelector(`[name="${feature.name}"]`);
      if (!input) throw new Error(`Missing field: ${feature.name}`);
      const rawValue = input.value.trim();
      if (rawValue === "") throw new Error(`${feature.label} is required.`);

      const value = feature.numeric ? Number(rawValue) : rawValue;
      if (feature.numeric && !Number.isFinite(value)) {
        throw new Error(`${feature.label} must be a valid number.`);
      }
      if (
        feature.numeric
        && ((feature.min !== undefined && value < feature.min)
          || (feature.max !== undefined && value > feature.max))
      ) {
        throw new Error(`${feature.label} is outside its valid range.`);
      }
      if (feature.step === 1 && !Number.isInteger(value)) {
        throw new Error(`${feature.label} must be a whole number.`);
      }
      features[feature.name] = value;
    }
    return features;
  }

  function getPreviousSample() {
    try {
      const sample = JSON.parse(localStorage.getItem(sampleStorageKey) || "null");
      return {
        previous_severity: sample?.severity,
        previous_sample_id: sample?.id
      };
    } catch (error) {
      return {};
    }
  }

  function rememberSample(sampleId, severity) {
    try {
      localStorage.setItem(sampleStorageKey, JSON.stringify({
        id: sampleId,
        severity
      }));
    } catch (error) {
      // The API also avoids repeating the last sample for this server process.
    }
  }

  async function fillSample() {
    if (sampleLoadPromise) return sampleLoadPromise;

    const sampleButton = document.getElementById("samplePrediction");
    const sampleStatus = document.getElementById("predictionSampleStatus");
    const submitButton = document.querySelector('#predictionForm button[type="submit"]');
    const inputs = document.querySelectorAll("#predictionFields input, #predictionFields select");
    sampleButton.disabled = true;
    submitButton.disabled = true;
    inputs.forEach(input => { input.disabled = true; });
    sampleStatus.textContent = "Finding a validated real accident record...";

    sampleLoadPromise = (async () => {
      try {
        const sample = await RoadSafeAPI.predictionSample(getPreviousSample());
        if (!sample?.available || !sample.features || !sample.inputs) {
          throw new Error(sample?.message || "A validated real dataset example is unavailable.");
        }

        sampleFeatures = sample.features;
        simplifiedFeatures.forEach(feature => {
          const input = document.querySelector(`[name="${feature.name}"]`);
          input.value = String(sample.inputs[feature.name]);
          input.dispatchEvent(new Event("input", { bubbles:true }));
          input.dispatchEvent(new Event("change", { bubbles:true }));
        });

        const result = await RoadSafeAPI.predict(sampleFeatures, { recordHistory:false });
        displayResult(result, { showHistoryWarning:false });
        window.RoadSafeVibrationAlerts?.handlePrediction(
          result.prediction.severity,
          sampleFeatures
        );
        rememberSample(sample.sample_id, result.prediction.severity);

        const counts = sample.validated_sample_counts || {};
        const availability = [1, 2, 3, 4]
          .map(severity => `L${severity}: ${counts[String(severity)] || 0}`)
          .join(" · ");
        sampleStatus.textContent =
          `Real accident sample loaded (${sample.sample_id}). Model prediction: Severity ${result.prediction.severity}. Validated samples: ${availability}.`;
      } catch (error) {
        sampleFeatures = null;
        sampleStatus.textContent = error.message;
        const errorContent = document.createElement("div");
        errorContent.className = "empty-result";
        const heading = document.createElement("h3");
        heading.textContent = "Sample prediction unavailable";
        const message = document.createElement("p");
        message.textContent = error.message;
        errorContent.append(heading, message);
        document.getElementById("predictionResult").replaceChildren(errorContent);
      } finally {
        sampleButton.disabled = false;
        submitButton.disabled = false;
        inputs.forEach(input => { input.disabled = false; });
      }
    })();

    try {
      await sampleLoadPromise;
    } finally {
      sampleLoadPromise = null;
    }
  }

  function displayResult(result, { showHistoryWarning = true } = {}) {
    const severity = result?.prediction?.severity;
    if (![1, 2, 3, 4].includes(severity)) {
      throw new Error("The backend returned an invalid severity prediction.");
    }

    const panel = document.getElementById("predictionResult");
    const resultContent = document.createElement("div");
    resultContent.className = "severity-result";
    const severityNumber = document.createElement("div");
    severityNumber.className = "severity-number";
    severityNumber.textContent = String(severity);
    resultContent.appendChild(severityNumber);

    const heading = document.createElement("h3");
    heading.textContent = `Level ${severity}${result.prediction.label ? ` — ${result.prediction.label}` : ""}`;
    resultContent.appendChild(heading);

    const message = document.createElement("p");
    message.textContent = result.message || "Returned by the trained model.";
    resultContent.appendChild(message);

    if (showHistoryWarning && result.history_saved === false) {
      const warning = document.createElement("p");
      warning.className = "error-state";
      warning.textContent = result.history_warning ||
        "Prediction completed, but it could not be saved to history.";
      resultContent.appendChild(warning);
    }

    const probabilities = result.prediction.class_probabilities || [];
    if (probabilities.length) {
      const probabilitySection = document.createElement("div");
      probabilitySection.className = "prediction-probabilities";
      const probabilityHeading = document.createElement("strong");
      probabilityHeading.textContent = "Model class probabilities";
      probabilitySection.appendChild(probabilityHeading);
      const probabilityList = document.createElement("ul");
      probabilities.forEach(item => {
        const row = document.createElement("li");
        row.textContent = `Level ${item.class}: ${(item.probability * 100).toFixed(2)}%`;
        probabilityList.appendChild(row);
      });
      probabilitySection.appendChild(probabilityList);
      resultContent.appendChild(probabilitySection);
    }

    panel.replaceChildren(resultContent);
  }

  async function submit(event) {
    event.preventDefault();
    const panel = document.getElementById("predictionResult");
    const submitButton = document.querySelector('#predictionForm button[type="submit"]');
    submitButton.disabled = true;
    panel.innerHTML = '<div class="empty-result"><h3>Predicting severity...</h3><p>Please wait while the FastAPI backend runs the Random Forest model.</p></div>';
    try {
      const features = collectValues();
      const result = await RoadSafeAPI.predict(features);
      displayResult(result);
      const severity = result.prediction.severity;
      window.RoadSafeVibrationAlerts?.handlePrediction(severity, features);
    } catch (error) {
      const errorContent = document.createElement("div");
      errorContent.className = "empty-result";
      const heading = document.createElement("h3");
      heading.textContent = "Prediction unavailable";
      const message = document.createElement("p");
      message.textContent = error.message;
      errorContent.append(heading, message);
      panel.replaceChildren(errorContent);
    } finally {
      submitButton.disabled = false;
    }
  }

  document.addEventListener("DOMContentLoaded", () => {
    buildFields();
    document.getElementById("predictionForm").addEventListener("submit", submit);
    document.getElementById("samplePrediction").addEventListener("click", fillSample);
  });
  return { collectValues, loadSample:fillSample };
})();
