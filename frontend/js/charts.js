/**
 * Plotly chart helpers — palette aligned with the dashboard theme.
 */

const Charts = (() => {
    const COLORS = {
        accent: "#0d8a7c",
        ink: "#0f2744",
        muted: "#5a6b7d",
        grid: "#d5dee8",
        soft: "#e8f4f2",
        text: "#152033",
        series: ["#0d8a7c", "#1c3a5f", "#c45c26", "#3d7ea6", "#7a5c8a"],
    };

    const layoutBase = {
        paper_bgcolor: "rgba(0,0,0,0)",
        plot_bgcolor: "rgba(0,0,0,0)",
        font: { color: COLORS.text, family: "Figtree, Segoe UI, sans-serif" },
        margin: { t: 40, r: 20, b: 50, l: 60 },
    };

    function empty(el, message) {
        if (!el || typeof Plotly === "undefined") return;
        Plotly.newPlot(
            el,
            [],
            {
                ...layoutBase,
                annotations: [
                    {
                        text: message,
                        xref: "paper",
                        yref: "paper",
                        x: 0.5,
                        y: 0.5,
                        showarrow: false,
                        font: { size: 14, color: COLORS.muted },
                    },
                ],
                xaxis: { visible: false },
                yaxis: { visible: false },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    function confidenceGauge(el, confidence) {
        const pct = Math.round((confidence || 0) * 100);
        Plotly.newPlot(
            el,
            [
                {
                    type: "indicator",
                    mode: "gauge+number",
                    value: pct,
                    number: { suffix: "%", font: { color: COLORS.ink } },
                    title: { text: "Prediction confidence", font: { color: COLORS.muted } },
                    gauge: {
                        axis: { range: [0, 100], tickcolor: COLORS.muted },
                        bar: { color: COLORS.accent },
                        bgcolor: "#f0f4f8",
                        borderwidth: 0,
                        steps: [
                            { range: [0, 50], color: "#e8eef5" },
                            { range: [50, 80], color: "#d7efeb" },
                            { range: [80, 100], color: "#bfe6df" },
                        ],
                    },
                },
            ],
            { ...layoutBase, height: 280, margin: { t: 50, b: 20, l: 30, r: 30 } },
            { responsive: true, displayModeBar: false }
        );
    }

    function classDistribution(el, distribution) {
        const labels = Object.keys(distribution || {});
        const values = Object.values(distribution || {});
        if (!labels.length) {
            empty(el, "No class distribution yet — train the model.");
            return;
        }
        Plotly.newPlot(
            el,
            [
                {
                    type: "bar",
                    x: labels,
                    y: values,
                    marker: {
                        color: values.map((_, i) => COLORS.series[i % COLORS.series.length]),
                    },
                },
            ],
            {
                ...layoutBase,
                title: { text: "Class distribution", font: { color: COLORS.ink } },
                yaxis: { title: "Count", gridcolor: COLORS.grid, zerolinecolor: COLORS.grid },
                xaxis: { title: "Severity" },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    function confusionMatrix(el, matrix, labels) {
        if (!matrix || !matrix.length) {
            empty(el, "No confusion matrix available.");
            return;
        }
        Plotly.newPlot(
            el,
            [
                {
                    type: "heatmap",
                    z: matrix,
                    x: labels,
                    y: labels,
                    colorscale: [
                        [0, "#f0f4f8"],
                        [0.5, "#7ecfc4"],
                        [1, "#0d8a7c"],
                    ],
                    text: matrix.map((row) => row.map(String)),
                    texttemplate: "%{text}",
                    hoverongaps: false,
                },
            ],
            {
                ...layoutBase,
                title: { text: "Confusion matrix", font: { color: COLORS.ink } },
                xaxis: { title: "Predicted" },
                yaxis: { title: "Actual", autorange: "reversed" },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    function rocCurves(el, curves) {
        if (!curves || !curves.length) {
            empty(el, "No ROC data — train the model.");
            return;
        }
        const traces = curves.map((curve, i) => ({
            x: curve.fpr,
            y: curve.tpr,
            mode: "lines",
            line: { color: COLORS.series[i % COLORS.series.length], width: 2.5 },
            name: `${curve.class}${curve.auc != null ? ` (AUC ${curve.auc.toFixed(3)})` : ""}`,
        }));
        traces.push({
            x: [0, 1],
            y: [0, 1],
            mode: "lines",
            name: "Chance",
            line: { dash: "dash", color: COLORS.muted },
        });
        Plotly.newPlot(
            el,
            traces,
            {
                ...layoutBase,
                title: { text: "ROC curves (OvR)", font: { color: COLORS.ink } },
                xaxis: { title: "FPR", range: [0, 1], gridcolor: COLORS.grid },
                yaxis: { title: "TPR", range: [0, 1], gridcolor: COLORS.grid },
                legend: { bgcolor: "rgba(255,255,255,0.8)" },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    function prCurves(el, curves) {
        if (!curves || !curves.length) {
            empty(el, "No Precision/Recall data — train the model.");
            return;
        }
        const traces = curves.map((curve, i) => ({
            x: curve.recall,
            y: curve.precision,
            mode: "lines",
            line: { color: COLORS.series[i % COLORS.series.length], width: 2.5 },
            name: `${curve.class}${
                curve.average_precision != null
                    ? ` (AP ${curve.average_precision.toFixed(3)})`
                    : ""
            }`,
        }));
        Plotly.newPlot(
            el,
            traces,
            {
                ...layoutBase,
                title: { text: "Precision–Recall curves", font: { color: COLORS.ink } },
                xaxis: { title: "Recall", range: [0, 1], gridcolor: COLORS.grid },
                yaxis: { title: "Precision", range: [0, 1], gridcolor: COLORS.grid },
                legend: { bgcolor: "rgba(255,255,255,0.8)" },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    function featureImportance(el, features) {
        const top = (features || []).slice(0, 15).reverse();
        if (!top.length) {
            empty(el, "No feature importance — train the model.");
            return;
        }
        Plotly.newPlot(
            el,
            [
                {
                    type: "bar",
                    orientation: "h",
                    x: top.map((f) => f.importance),
                    y: top.map((f) => f.feature),
                    marker: { color: COLORS.accent },
                },
            ],
            {
                ...layoutBase,
                title: { text: "Top feature importance", font: { color: COLORS.ink } },
                margin: { t: 40, r: 20, b: 40, l: 160 },
                xaxis: { title: "Importance", gridcolor: COLORS.grid },
            },
            { responsive: true, displayModeBar: false }
        );
    }

    return {
        empty,
        confidenceGauge,
        classDistribution,
        confusionMatrix,
        rocCurves,
        prCurves,
        featureImportance,
    };
})();


let dashboardData = null;

async function loadDashboardData() {
    try {
        const [dashboardResponse, lookupData] = await Promise.all([
            ApiClient.getDashboard(),
            ApiClient.getLookupData()
        ]);

        dashboardData = dashboardResponse;

        console.log("Dashboard data:", dashboardData);
        console.log("Lookup data:", lookupData);

        accidentTypeMap = Object.fromEntries(
            (lookupData.accident_types || []).map((type) => [
                type.accidents_type_id,
                type.accidents_type
            ])
        );

        hourCodeMap = Object.fromEntries(
            (lookupData.hours || []).map((hour) => [
                hour.accident_time_code,
                hour.accidents_time
            ])
        );

        updateKpis(dashboardData);
        createHeatmapTable(dashboardData);
        createTypeChart(dashboardData);
        createSpeedSeverityChart(dashboardData);
        createAccidentsMap(dashboardData);
        populateFilters(lookupData);
        bindDashboardFilters();

    } catch (error) {
        console.error("Failed to load dashboard data:", error);
    }
}

window.loadDashboardData = loadDashboardData;

function updateKpis(data) {

    // Total accidents
    document.getElementById("totalAccidents").textContent =
        data.accidents.length.toLocaleString();

    // Accidents with pedestrians
    document.getElementById("pedestrianAccidents").textContent =
        data.pedestrian_accidents.length.toLocaleString();

    // Accidents with objects
    document.getElementById("objectAccidents").textContent =
        data.object_accidents.length.toLocaleString();
}

function createHeatmapTable(data) {
    const container = document.getElementById("heatmapTable");

    const days = [
        "ראשון",
        "שני",
        "שלישי",
        "רביעי",
        "חמישי",
        "שישי",
        "שבת"
    ];

    const hourCodes = Object.keys(hourCodeMap)
        .map(Number)
        .sort((a, b) => a - b);

    const counts = {};

    for (const day of days) {
        counts[day] = {};

        for (const hourCode of hourCodes) {
            counts[day][hourCode] = 0;
        }
    }

    data.accidents.forEach((accident) => {
        const day = accident.accident_day_of_week;
        const hourCode = accident.accident_hour;

        if (counts[day] && counts[day][hourCode] !== undefined) {
            counts[day][hourCode]++;
        }
    });

    let maxValue = 0;

    for (const day of days) {
        for (const hourCode of hourCodes) {
            if (counts[day][hourCode] > maxValue) {
                maxValue = counts[day][hourCode];
            }
        }
    }

    let html = "<table class='heatmap-table'>";

    html += "<thead><tr><th>יום בשבוע</th>";

    for (const hourCode of hourCodes) {
        html += `<th>${hourCodeMap[hourCode]}</th>`;
    }

    html += "</tr></thead><tbody>";

    for (const day of days) {
        html += `<tr><th>${day}</th>`;

        for (const hourCode of hourCodes) {
            const value = counts[day][hourCode];

            const intensity = value / maxValue;

            const lightness = 100 - intensity * 55;

            html += `
                <td
                    style="background-color:hsl(0,100%,${lightness}%);"
                >
                    ${value}
                </td>
            `;
        }

        html += "</tr>";
    }

    html += "</tbody></table>";

    container.innerHTML = html;
}

/////
let accidentTypeMap = {};
let typeChartInstance = null;

async function loadAccidentTypes() {
    const lookupData = await ApiClient.getLookupData();

    accidentTypeMap = Object.fromEntries(
        lookupData.accident_types.map((type) => [
            type.accidents_type_id,
            type.accidents_type
        ])
    );
}
////

function createTypeChart(data) {
    const canvas = document.getElementById("typeChart");

    if (!canvas) {
        console.error("Element with id typeChart was not found");
        return;
    }

    const typeCounts = {};

    data.accidents.forEach((accident) => {
        const typeCode = accident.accident_type;

        if (typeCode === null || typeCode === undefined) {
            return;
        }

        if (typeCounts[typeCode] === undefined) {
            typeCounts[typeCode] = 0;
        }

        typeCounts[typeCode]++;
    });

    const sortedTypes = Object.entries(typeCounts)
        .sort((firstType, secondType) => secondType[1] - firstType[1]);

    const labels = sortedTypes.map(([typeCode]) => {
        return accidentTypeMap[typeCode] ?? `סוג לא ידוע (${typeCode})`;
    });

    const values = sortedTypes.map(([, count]) => count);

    if (typeChartInstance) {
        typeChartInstance.destroy();
    }

    typeChartInstance = new Chart(canvas, {
        type: "bar",

        data: {
            labels: labels,

            datasets: [
                {
                    label: "מספר תאונות",
                    data: values,
                    borderWidth: 1
                }
            ]
        },

        options: {
            indexAxis: "y",
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                },

                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return `מספר תאונות: ${context.raw.toLocaleString()}`;
                        }
                    }
                }
            },

            scales: {
                x: {
                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "מספר תאונות"
                    },

                    ticks: {
                        precision: 0
                    }
                },

                y: {
                    ticks: {
                        autoSkip: false
                    }
                }
            }
        }
    });
}

const speedLimitMap = {
    0: "לא ידוע",
    1: "עד 50 קמ״ש",
    2: "60 קמ״ש",
    3: "70 קמ״ש",
    4: "80 קמ״ש",
    5: "90 קמ״ש",
    6: "100 קמ״ש",
    7: "110 קמ״ש",
    8: "מעל 110 קמ״ש"
};
let speedSeverityChartInstance = null;

function createSpeedSeverityChart(data) {
    const canvas = document.getElementById("speedSeverityChart");

    if (!canvas) {
        console.error("Element with id speedSeverityChart was not found");
        return;
    }

    const severityLevels = ["קלה", "קשה", "קטלנית"];
    const countsBySpeed = {};

    data.accidents.forEach((accident) => {
        const speedCode = accident.accident_speed_limit;
        const severity = accident.accident_severity;

        if (
            speedCode === null ||
            speedCode === undefined ||
            !severityLevels.includes(severity)
        ) {
            return;
        }

        if (!countsBySpeed[speedCode]) {
            countsBySpeed[speedCode] = {
                קלה: 0,
                קשה: 0,
                קטלנית: 0
            };
        }

        countsBySpeed[speedCode][severity]++;
    });

    const speedCodes = Object.keys(countsBySpeed)
        .map(Number)
        .sort((firstCode, secondCode) => firstCode - secondCode);

    const labels = speedCodes.map((speedCode) => {
        return speedLimitMap[speedCode] ?? `קוד לא ידוע (${speedCode})`;
    });

    const lightAccidents = speedCodes.map((speedCode) => {
        return countsBySpeed[speedCode]["קלה"];
    });

    const seriousAccidents = speedCodes.map((speedCode) => {
        return countsBySpeed[speedCode]["קשה"];
    });

    const fatalAccidents = speedCodes.map((speedCode) => {
        return countsBySpeed[speedCode]["קטלנית"];
    });

    if (speedSeverityChartInstance) {
        speedSeverityChartInstance.destroy();
    }

    speedSeverityChartInstance = new Chart(canvas, {
        type: "bar",

        data: {
            labels: labels,

            datasets: [
                {
                    label: "קלה",
                    data: lightAccidents,
                    backgroundColor: "#4caf50"
                },
                {
                    label: "קשה",
                    data: seriousAccidents,
                    backgroundColor: "#ff9800"
                },
                {
                    label: "קטלנית",
                    data: fatalAccidents,
                    backgroundColor: "#f44336"
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: true,
                    position: "top"
                },

                tooltip: {
                    callbacks: {
                        label: function (context) {
                            return `${context.dataset.label}: ${context.raw.toLocaleString()}`;
                        }
                    }
                }
            },

            scales: {
                x: {
                    stacked: true,

                    title: {
                        display: true,
                        text: "מהירות מותרת"
                    }
                },

                y: {
                    stacked: true,
                    beginAtZero: true,

                    title: {
                        display: true,
                        text: "מספר תאונות"
                    },

                    ticks: {
                        precision: 0
                    }
                }
            }
        }
    });
}

let accidentsMap = null;

function createAccidentsMap(data) {
    const mapElement = document.getElementById("accidentsMap");

    if (!mapElement) {
        console.error("Element with id accidentsMap was not found");
        return;
    }

    if (accidentsMap) {
        accidentsMap.remove();
        accidentsMap = null;
    }

    accidentsMap = L.map("accidentsMap").setView(
        [31.8, 35.0],
        8
    );

    L.tileLayer(
        "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
        {
            maxZoom: 19,
            attribution: "&copy; OpenStreetMap contributors"
        }
    ).addTo(accidentsMap);

    // קבוצה שמרכזת סמנים קרובים
    const markerCluster = L.markerClusterGroup({
        chunkedLoading: true,
        chunkInterval: 100,
        chunkDelay: 20,
        removeOutsideVisibleBounds: true
    });

    const validCoordinates = [];

    data.accidents.forEach((accident) => {
        const latitude = Number(accident.accident_Latitude);
        const longitude = Number(accident.accident_Longitude);

        const coordinatesAreValid =
            Number.isFinite(latitude) &&
            Number.isFinite(longitude) &&
            latitude >= 29 &&
            latitude <= 34 &&
            longitude >= 34 &&
            longitude <= 36;

        if (!coordinatesAreValid) {
            return;
        }

        const marker = L.marker([latitude, longitude]);

        marker.bindPopup(`
            <div dir="rtl">
                <strong>מספר תאונה:</strong>
                ${accident.accident_id ?? "לא ידוע"}
                <br>

                <strong>חומרת התאונה:</strong>
                ${accident.accident_severity ?? "לא ידוע"}
                <br>

                <strong>מהירות מותרת:</strong>
                ${
                    speedLimitMap[accident.accident_speed_limit] ??
                    "לא ידוע"
                }
            </div>
        `);

        markerCluster.addLayer(marker);
        validCoordinates.push([latitude, longitude]);
    });

    // מוסיפים את כל הקבוצה למפה בפעם אחת
    accidentsMap.addLayer(markerCluster);

    setTimeout(() => {
        accidentsMap.invalidateSize(true);

        if (validCoordinates.length > 0) {
            accidentsMap.fitBounds(
                L.latLngBounds(validCoordinates),
                {
                    padding: [30, 30],
                    maxZoom: 12
                }
            );
        }
    }, 200);

    console.log("Markers added:", validCoordinates.length);
}

function populateFilters(lookupData) {
    const cityFilter = document.getElementById("cityFilter");
    const severityFilter = document.getElementById("severityFilter");
    const typeFilter = document.getElementById("typeFilter");

    cityFilter.innerHTML = `<option value="">All Cities</option>`;
    severityFilter.innerHTML = `<option value="">All Severities</option>`;
    typeFilter.innerHTML = `<option value="">All Accident Types</option>`;

    (lookupData.cities || []).forEach((city) => {
        const option = document.createElement("option");
        option.value = city.city_id;
        option.textContent = city.city_name;
        cityFilter.appendChild(option);
    });

    ["קלה", "קשה", "קטלנית"].forEach((severity) => {
        const option = document.createElement("option");
        option.value = severity;
        option.textContent = severity;
        severityFilter.appendChild(option);
    });

    (lookupData.accident_types || []).forEach((type) => {
        const option = document.createElement("option");
        option.value = type.accidents_type_id;
        option.textContent = type.accidents_type;
        typeFilter.appendChild(option);
    });
}

function applyDashboardFilters() {
    if (!dashboardData) {
        return;
    }

    const selectedCity = document.getElementById("cityFilter").value;
    const selectedSeverity = document.getElementById("severityFilter").value;
    const selectedType = document.getElementById("typeFilter").value;

    const filteredAccidents = dashboardData.accidents.filter((accident) => {
        const matchesCity =
            !selectedCity ||
            String(accident.accident_city) === selectedCity;

        const matchesSeverity =
            !selectedSeverity ||
            accident.accident_severity === selectedSeverity;

        const matchesType =
            !selectedType ||
            String(accident.accident_type) === selectedType;

        return matchesCity && matchesSeverity && matchesType;
    });

    const filteredAccidentIds = new Set(
        filteredAccidents.map((accident) => accident.accident_id)
    );

    const filteredData = {
        ...dashboardData,
        accidents: filteredAccidents,

        object_accidents: (dashboardData.object_accidents || []).filter(
            (row) => filteredAccidentIds.has(row.accident_id)
        ),

        pedestrian_accidents: (dashboardData.pedestrian_accidents || []).filter(
            (row) => filteredAccidentIds.has(row.accident_id)
        )
    };

    updateKpis(filteredData);
    createHeatmapTable(filteredData);
    createTypeChart(filteredData);
    createSpeedSeverityChart(filteredData);
    createAccidentsMap(filteredData);
}


let dashboardFiltersBound = false;

function bindDashboardFilters() {
    if (dashboardFiltersBound) {
        return;
    }

    document
        .getElementById("cityFilter")
        .addEventListener("change", applyDashboardFilters);

    document
        .getElementById("severityFilter")
        .addEventListener("change", applyDashboardFilters);

    document
        .getElementById("typeFilter")
        .addEventListener("change", applyDashboardFilters);

    dashboardFiltersBound = true;
}


