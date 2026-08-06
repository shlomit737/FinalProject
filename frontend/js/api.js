/**
 * Thin REST client for the Accident Prediction FastAPI backend.
 * Base URL is configurable (default http://127.0.0.1:8000).
 */

const ApiClient = (() => {
    let baseUrl = localStorage.getItem("roadai_api_base") || "http://127.0.0.1:8000";

    function getBaseUrl() {
        return baseUrl.replace(/\/$/, "");
    }

    function setBaseUrl(url) {
        baseUrl = (url || "http://127.0.0.1:8000").replace(/\/$/, "");
        localStorage.setItem("roadai_api_base", baseUrl);
    }

    async function request(path, options = {}) {
        const url = `${getBaseUrl()}${path}`;
        const headers = { ...(options.headers || {}) };
        // Only set JSON content-type when sending a body.
        // Putting it on GET forces a CORS preflight that many setups fail.
        if (options.body != null && !headers["Content-Type"]) {
            headers["Content-Type"] = "application/json";
        }

        let response;
        try {
            response = await fetch(url, {
                ...options,
                headers,
            });
        } catch (err) {
            const error = new Error(
                `Cannot reach API at ${getBaseUrl()}. Is the backend running? (${err.message})`
            );
            error.status = 0;
            throw error;
        }

        const text = await response.text();
        let data = null;
        if (text) {
            try {
                data = JSON.parse(text);
            } catch {
                data = { detail: text };
            }
        }

        if (!response.ok) {
            const error = new Error(formatErrorDetail(data) || `HTTP ${response.status}`);
            error.status = response.status;
            error.payload = data;
            throw error;
        }

        return data;
    }

    function formatErrorDetail(data) {
        if (!data) return "";
        let detail = "";
        if (typeof data.detail === "string") detail = data.detail;
        else if (Array.isArray(data.detail)) {
            detail = data.detail
                .map((item) => {
                    const loc = Array.isArray(item.loc) ? item.loc.join(".") : "";
                    return loc ? `${loc}: ${item.msg}` : item.msg;
                })
                .join("; ");
        } else {
            detail = data.message || "";
        }

        if (/Access denied|1045|config\.ini/i.test(detail)) {
            return (
                "Database login failed. Open config.ini, set the correct MySQL " +
                "user/password, make sure the database exists, then restart python main.py. " +
                "(" + detail + ")"
            );
        }
        return detail;
    }

    return {
        getBaseUrl,
        setBaseUrl,
        getRoot: () => request("/"),
        getHealth: () => request("/health"),
        train: () => request("/train", { method: "POST" }),
        predict: (body) => request("/predict", { method: "POST", body: JSON.stringify(body) }),
        save: (body) => request("/save", { method: "POST", body: JSON.stringify(body) }),
        getHistory: () => request("/history"),
        getDashboard: () => request("/dashboard"),
        getMetrics: () => request("/metrics"),
        getFeatureImportance: () => request("/feature-importance"),
        getConfusionMatrix: () => request("/confusion-matrix"),
        getModelInfo: () => request("/model-info"),
        getLookupData: () => request("/lookup-data"),
    };
})();
