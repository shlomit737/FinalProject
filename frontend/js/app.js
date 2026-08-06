/**
 * RoadAI dashboard app — pages, forms, and API wiring.
 */

(() => {
    const SEVERITIES = ["קלה", "קשה", "קטלנית"];
    let lastAccidentPayload = null;
    let lastPrediction = null;

    const els = {
        apiBase: document.getElementById("apiBase"),
        healthBadge: document.getElementById("healthBadge"),
        loadingOverlay: document.getElementById("loadingOverlay"),
        loadingText: document.getElementById("loadingText"),
        trainBtn: document.getElementById("trainBtn"),
        modelStatus: document.getElementById("modelStatus"),
        modelInfoCards: document.getElementById("modelInfoCards"),
        classificationReport: document.getElementById("classificationReport"),
        predictForm: document.getElementById("predictForm"),
        predictStatus: document.getElementById("predictStatus"),
        predictResult: document.getElementById("predictResult"),
        predLabel: document.getElementById("predLabel"),
        predConfidence: document.getElementById("predConfidence"),
        confidenceChart: document.getElementById("confidenceChart"),
        actualSeverity: document.getElementById("actualSeverity"),
        saveBtn: document.getElementById("saveBtn"),
        saveStatus: document.getElementById("saveStatus"),
        refreshStatsBtn: document.getElementById("refreshStatsBtn"),
        statsStatus: document.getElementById("statsStatus"),
        historyTableBody: document.querySelector("#historyTable tbody"),
        classDistChart: document.getElementById("classDistChart"),
        refreshVizBtn: document.getElementById("refreshVizBtn"),
        vizStatus: document.getElementById("vizStatus"),
        cmChart: document.getElementById("cmChart"),
        rocChart: document.getElementById("rocChart"),
        prChart: document.getElementById("prChart"),
        fiChart: document.getElementById("fiChart"),
    };

    function showLoading(text) {
        els.loadingText.textContent = text || "Working…";
        els.loadingOverlay.hidden = false;
        els.loadingOverlay.classList.add("is-visible");
    }

    function hideLoading() {
        els.loadingOverlay.hidden = true;
        els.loadingOverlay.classList.remove("is-visible");
    }

    function showAlert(el, message, type) {
        if (!el) return;
        el.hidden = !message;
        el.textContent = message || "";
        el.className = `alert alert-${type || "info"}`;
    }

    function pct(value) {
        return `${Math.round((Number(value) || 0) * 1000) / 10}%`;
    }

    function goToPage(pageId) {
        document.querySelectorAll(".page").forEach((page) => {
            page.classList.toggle("active", page.id === `page-${pageId}`);
        });
        document.querySelectorAll(".nav-link").forEach((link) => {
            link.classList.toggle("active", link.dataset.page === pageId);
        });

        if (pageId === "model") loadModelPage();
        if (pageId === "statistics") loadStatistics();
        if (pageId === "visualizations") loadVisualizations();
        if (
            pageId === "about" &&
            typeof window.loadDashboardData === "function"
        ) {
            window.loadDashboardData();
        }
    }

    function renderMetricCards(metrics, modelInfo) {
        const items = [
            { label: "Accuracy", value: metrics ? metrics.accuracy.toFixed(3) : "—" },
            { label: "Precision", value: metrics ? metrics.precision.toFixed(3) : "—" },
            { label: "Recall", value: metrics ? metrics.recall.toFixed(3) : "—" },
            { label: "F1 Score", value: metrics ? metrics.f1_score.toFixed(3) : "—" },
            { label: "ROC AUC", value: metrics ? metrics.auc.toFixed(3) : "—" },
            {
                label: "Model ready",
                value: modelInfo && modelInfo.ready ? "Yes" : "No",
            },
        ];
        els.modelInfoCards.innerHTML = items
            .map(
                (item) => `
            <div class="metric-card">
                <span>${item.label}</span>
                <strong>${item.value}</strong>
            </div>`
            )
            .join("");
    }

    async function checkHealth() {
        try {
            const health = await ApiClient.getHealth();
            const ok = health && health.status === "ok";
            els.healthBadge.textContent = ok ? "API ok" : "API issue";
            els.healthBadge.className = `badge ${ok ? "badge-ok" : "badge-err"}`;
        } catch {
            els.healthBadge.textContent = "API offline";
            els.healthBadge.className = "badge badge-err";
        }
    }

    async function loadModelPage() {
        showAlert(els.modelStatus, "", "info");
        let metrics = null;
        let modelInfo = null;

        try {
            modelInfo = await ApiClient.getModelInfo();
        } catch (err) {
            showAlert(els.modelStatus, err.message, "error");
        }

        try {
            metrics = await ApiClient.getMetrics();
            els.classificationReport.textContent = metrics.report || "No report.";
        } catch (err) {
            els.classificationReport.textContent =
                "No metrics yet. Click “Train Model” to evaluate the CatBoost classifier.";
            if (!modelInfo) showAlert(els.modelStatus, err.message, "error");
        }

        renderMetricCards(metrics, modelInfo);

        if (modelInfo) {
            const bits = [
                modelInfo.model_type || "CatBoost",
                modelInfo.ready ? "ready" : "not loaded",
                modelInfo.feature_count != null ? `${modelInfo.feature_count} features` : null,
                modelInfo.loaded_from_disk ? "loaded from disk" : null,
            ].filter(Boolean);
            showAlert(els.modelStatus, bits.join(" · "), modelInfo.ready ? "ok" : "info");
        }
    }

    async function trainModel() {
        showLoading("Training CatBoost model…");
        showAlert(els.modelStatus, "", "info");
        try {
            const result = await ApiClient.train();
            showAlert(
                els.modelStatus,
                `Training complete — accuracy ${result.accuracy.toFixed(3)}, AUC ${result.auc_cb.toFixed(3)}`,
                "ok"
            );
            els.classificationReport.textContent = result.report || "";
            await loadModelPage();
        } catch (err) {
            showAlert(els.modelStatus, err.message, "error");
        } finally {
            hideLoading();
        }
    }

    function populateSelect(select, values, optional = false) {
        select.innerHTML = "";

        if (optional) {
            const option = document.createElement("option");
            option.value = "";
            option.textContent = "Not applicable";
            select.appendChild(option);
        }

        values.forEach(value => {
            const option = document.createElement("option");
            option.value = value;
            option.textContent = value;
            select.appendChild(option);
        });
    }

    function uniqueValues(rows, field) {
        return [...new Set(
            rows
                .map(r => r[field])
                .filter(v => v !== null && v !== "")
        )].sort();
    }

    function populateMappedSelect(select, rows, codeField, labelField) {
        select.innerHTML = "";

        rows.forEach((row) => {
            const code = row[codeField];
            const label = row[labelField];

            const option = document.createElement("option");

            option.value = code;

            option.textContent = `${code} - ${label}`;

            select.appendChild(option);
        });
    }

    async function loadPredictionOptions() {
        const [data, lookupData] = await Promise.all([
            ApiClient.getDashboard(),
            ApiClient.getLookupData()
        ]);

        const accidents = data.accidents || [];

        populateSelect(
            document.getElementById("accident_road_condition"),
            uniqueValues(accidents, "accident_road_condition")
        );

        populateSelect(
            document.getElementById("accident_lighting"),
            uniqueValues(accidents, "accident_lighting")
        );
        populateSelect(
            document.getElementById("accident_road_width"),
            uniqueValues(accidents, "accident_road_width")
        );
        populateMappedSelect(
            document.getElementById("accident_hour"),
            lookupData.hours || [],
            "accident_time_code",
            "accidents_time"
        );

        populateMappedSelect(
            document.getElementById("accident_type"),
            lookupData.accident_types || [],
            "accidents_type_id",
            "accidents_type"
        );

        populateMappedSelect(
            document.getElementById("accident_city"),
            lookupData.cities || [],
            "city_id",
            "city_name"
        );
        populateSelect(
            document.getElementById("accident_road_sign"),
            uniqueValues(accidents, "accident_road_sign")
        );
        populateSelect(
            document.getElementById("accident_day_type"),
            uniqueValues(accidents, "accident_day_type")
        );
        populateSelect(
            document.getElementById("accident_road_type"),
            uniqueValues(accidents, "accident_road_type")
        );
        populateSelect(
            document.getElementById("accident_weather"),
            uniqueValues(accidents, "accident_weather")
        );
        populateSelect(
            document.getElementById("accident_road_surface"),
            uniqueValues(accidents, "accident_road_surface")
        );
        populateSelect(
            document.getElementById("accident_speed_limit"),
            uniqueValues(accidents, "accident_speed_limit")
        );
        populateSelect(
            document.getElementById("accident_police_unit"),
            uniqueValues(accidents, "accident_police_unit")
        );
        populateSelect(
            document.getElementById("accident_day_night"),
            uniqueValues(accidents, "accident_day_night")
        );
        populateSelect(
            document.getElementById("accident_day_of_week"),
            uniqueValues(accidents, "accident_day_of_week")
        );
        populateSelect(
            document.getElementById("accident_month"),
            uniqueValues(accidents, "accident_month")
        );
        populateSelect(
            document.getElementById("accident_multi_lane_road"),
            uniqueValues(accidents, "accident_multi_lane_road")
        );
        populateSelect(
            document.getElementById("accident_single_lane_road"),
            uniqueValues(accidents, "accident_single_lane_road")
        );
        populateSelect(
            document.getElementById("accident_object_type"),
            uniqueValues(data.object_accidents, "accident_object_type"),
            true
        );
        populateSelect(
            document.getElementById("accident_object_distance"),
            uniqueValues(data.object_accidents, "accident_object_distance"),
            true
        );
        populateSelect(
            document.getElementById("accident_did_not_cross"),
            uniqueValues(data.pedestrian_accidents, "accident_did_not_cross"),
            true
        );
        populateSelect(
            document.getElementById("accident_crossing_location"),
            uniqueValues(data.pedestrian_accidents, "accident_crossing_location"),
            true
        );
        populateSelect(
            document.getElementById("accident_crossing_direction"),
            uniqueValues(data.pedestrian_accidents, "accident_crossing_direction"),
            true
        );
        populateSelect(
            document.getElementById("accident_crossing_type"),
            uniqueValues(data.pedestrian_accidents, "accident_crossing_type"),
            true
        );
    }

    function readPredictForm() {
        const form = new FormData(els.predictForm);
        const optional = [
            "accident_object_type",
            "accident_object_distance",
            "accident_did_not_cross",
            "accident_crossing_location",
            "accident_crossing_direction",
            "accident_crossing_type",
        ];

        const payload = {
            accident_id: Number(form.get("accident_id")),
            accident_road_condition: String(form.get("accident_road_condition") || "").trim(),
            accident_lighting: String(form.get("accident_lighting") || "").trim(),
            accident_road_width: String(form.get("accident_road_width") || "").trim(),
            accident_hour: Number(form.get("accident_hour")),
            accident_type: String(form.get("accident_type") || "").trim(),
            accident_city: String(form.get("accident_city") || "").trim(),
            accident_road_sign: String(form.get("accident_road_sign") || "").trim(),
            accident_day_type: String(form.get("accident_day_type") || "").trim(),
            accident_road_type: String(form.get("accident_road_type") || "").trim(),
            accident_weather: String(form.get("accident_weather") || "").trim(),
            accident_road_surface: String(form.get("accident_road_surface") || "").trim(),
            accident_speed_limit: Number(form.get("accident_speed_limit")),
            accident_police_unit: String(form.get("accident_police_unit") || "").trim(),
            accident_day_night: String(form.get("accident_day_night") || "").trim(),
            accident_day_of_week: String(form.get("accident_day_of_week") || "").trim(),
            accident_month: Number(form.get("accident_month")),
            accident_multi_lane_road: String(form.get("accident_multi_lane_road") || "").trim(),
            accident_single_lane_road: String(form.get("accident_single_lane_road") || "").trim(),
            accident_Latitude: Number(form.get("accident_Latitude")),
            accident_Longitude: Number(form.get("accident_Longitude")),
        };

        optional.forEach((key) => {
            const raw = String(form.get(key) || "").trim();
            payload[key] = raw ? raw : null;
        });

        return payload;
    }

    async function onPredict(event) {
        event.preventDefault();

        showAlert(els.predictStatus, "", "info");
        els.predictResult.hidden = true;

        const payload = readPredictForm();
        const actualSeverity = els.actualSeverity.value;

        if (!actualSeverity) {
            showAlert(
                els.predictStatus,
                "Please select the actual accident severity.",
                "error"
            );
            return;
        }

        showLoading("Running prediction and saving accident…");

        try {
            // מבצע את החיזוי, אבל עדיין לא מציג אותו
            const result = await ApiClient.predict(payload);

            const predictedSeverity = String(result.prediction)
                .replace(/[\[\]'"]/g, "")
                .trim();

            // שומר את התאונה, הנתונים האופציונליים והחיזוי במסד
            await ApiClient.save({
                accident: payload,
                actual_severity: actualSeverity,
                prediction_result: predictedSeverity,
                confidence: result.confidence
            });

            lastAccidentPayload = payload;
            lastPrediction = result;

            // מציג את החיזוי רק אחרי שהשמירה הצליחה
            els.predLabel.textContent = predictedSeverity;
            els.predConfidence.textContent = pct(result.confidence);

            Charts.confidenceGauge(
                els.confidenceChart,
                result.confidence
            );

            els.predictResult.hidden = false;

            showAlert(
                els.predictStatus,
                "Accident saved successfully. Prediction is ready.",
                "ok"
            );
        } catch (err) {
            els.predictResult.hidden = true;
            showAlert(
                els.predictStatus,
                err.message,
                "error"
            );
        } finally {
            hideLoading();
        }
    }

    async function loadStatistics() {
        showAlert(els.statsStatus, "", "info");
        els.historyTableBody.innerHTML = "";

        try {
            const metrics = await ApiClient.getMetrics();
            Charts.classDistribution(els.classDistChart, metrics.class_distribution || {});
        } catch {
            try {
                const dash = await ApiClient.getDashboard();
                const counts = {};
                (dash.accidents || []).forEach((row) => {
                    const key = row.accident_severity || "unknown";
                    counts[key] = (counts[key] || 0) + 1;
                });
                Charts.classDistribution(els.classDistChart, counts);
            } catch (err) {
                Charts.empty(els.classDistChart, "Class distribution unavailable.");
                showAlert(els.statsStatus, err.message, "error");
            }
        }

        try {
            const history = await ApiClient.getHistory();
            const rows = history.predictions || [];
            if (!rows.length) {
                showAlert(els.statsStatus, "History is empty.", "info");
            }
            els.historyTableBody.innerHTML = rows
                .map(
                    (row) => `
                <tr class="${
                    row.predicted_severity === row.actual_severity
                        ? "prediction-correct"
                        : "prediction-wrong"
                }">
                    <td>${row.prediction_id}</td>
                    <td>${row.accident_id}</td>
                    <td>${row.predicted_severity}</td>
                    <td>${row.actual_severity}</td>
                    <td>${pct(row.prediction_probability)}</td>
                    <td>${row.prediction_date ? new Date(row.prediction_date).toLocaleString() : ""}</td>
                </tr>`
                )
                .join("");
        } catch (err) {
            showAlert(
                els.statsStatus,
                err.status === 404
                    ? "No saved predictions yet."
                    : err.message,
                err.status === 404 ? "info" : "error"
            );
        }
    }

    async function loadVisualizations() {
        showAlert(els.vizStatus, "", "info");
        let metrics = null;

        try {
            metrics = await ApiClient.getMetrics();
            Charts.confusionMatrix(
                els.cmChart,
                metrics.confusion_matrix,
                metrics.confusion_matrix_labels || SEVERITIES
            );
            Charts.rocCurves(els.rocChart, metrics.roc_curves || []);
            Charts.prCurves(els.prChart, metrics.pr_curves || []);
            showAlert(els.vizStatus, "Charts from last training run.", "ok");
        } catch (err) {
            Charts.empty(els.rocChart, "Train the model to see ROC curves.");
            Charts.empty(els.prChart, "Train the model to see PR curves.");
            try {
                const cm = await ApiClient.getConfusionMatrix();
                Charts.confusionMatrix(els.cmChart, cm.matrix, cm.labels || SEVERITIES);
                showAlert(
                    els.vizStatus,
                    `Confusion matrix source: ${cm.source}. Train for full charts.`,
                    "info"
                );
            } catch (cmErr) {
                Charts.empty(els.cmChart, "No confusion matrix yet.");
                showAlert(els.vizStatus, cmErr.message || err.message, "error");
            }
        }

        try {
            const fi = await ApiClient.getFeatureImportance();
            Charts.featureImportance(els.fiChart, fi.features || []);
        } catch {
            Charts.empty(els.fiChart, "Train the model to see feature importance.");
        }
    }

    function bindEvents() {
        document.querySelectorAll(".nav-link").forEach((link) => {
            link.addEventListener("click", () => goToPage(link.dataset.page));
        });
        document.querySelectorAll("[data-go]").forEach((btn) => {
            btn.addEventListener("click", () => goToPage(btn.dataset.go));
        });

        // Prefer same-origin when dashboard is served from FastAPI /ui.
        // Otherwise always use this project's API at 127.0.0.1:8000 (not other repos).
        if (window.location.port === "8000" || window.location.pathname.startsWith("/ui")) {
            ApiClient.setBaseUrl(window.location.origin);
        } else if (!localStorage.getItem("roadai_api_base")) {
            ApiClient.setBaseUrl("http://127.0.0.1:8000");
        }
        els.apiBase.value = ApiClient.getBaseUrl();
        els.apiBase.addEventListener("change", () => {
            ApiClient.setBaseUrl(els.apiBase.value.trim());
            checkHealth();
        });

        els.trainBtn.addEventListener("click", trainModel);
        els.predictForm.addEventListener("submit", onPredict);
        els.refreshStatsBtn.addEventListener("click", loadStatistics);
        els.refreshVizBtn.addEventListener("click", loadVisualizations);
    }

    bindEvents();
    hideLoading();
    checkHealth();
    loadPredictionOptions();
})();
