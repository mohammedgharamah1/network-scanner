async function startScan() {
    const btn = document.getElementById("scan-btn");
    const btnText = document.getElementById("btn-text");
    const btnLoading = document.getElementById("btn-loading");
    const resultsSection = document.getElementById("results-section");
    const errorSection = document.getElementById("error-section");
    const networkInfo = document.getElementById("network-info");

    // Reset
    resultsSection.classList.add("hidden");
    errorSection.classList.add("hidden");
    networkInfo.classList.add("hidden");

    // Loading state
    btn.disabled = true;
    btnText.classList.add("hidden");
    btnLoading.classList.remove("hidden");

    try {
        const response = await fetch("/scan");
        const data = await response.json();

        if (data.error) {
            throw new Error(data.error);
        }

        renderResults(data);
    } catch (error) {
        document.getElementById("error-content").textContent =
            "Scan failed: " + error.message;
        errorSection.classList.remove("hidden");
    } finally {
        btn.disabled = false;
        btnText.classList.remove("hidden");
        btnLoading.classList.add("hidden");
    }
}

function renderResults(data) {
    // Network info
    document.getElementById("network-range").textContent = "Network: " + data.network;
    document.getElementById("device-count").textContent = data.device_count + " devices found";
    document.getElementById("network-info").classList.remove("hidden");

    // Table
    const tbody = document.getElementById("devices-table");
    tbody.innerHTML = "";

    data.devices.forEach(function (device, index) {
        const tr = document.createElement("tr");
        if (device.is_self) {
            tr.classList.add("is-self");
        }

        const typeClass = getTypeClass(device.type);

        var deviceName = device.hostname || "—";

        tr.innerHTML =
            "<td>" + (index + 1) + "</td>" +
            "<td>" + escapeHtml(deviceName) + "</td>" +
            "<td>" + escapeHtml(device.ip) + "</td>" +
            "<td>" + escapeHtml(device.mac) + "</td>" +
            "<td>" + escapeHtml(device.vendor) + "</td>" +
            '<td><span class="device-type ' + typeClass + '">' + escapeHtml(device.type) + "</span></td>";

        tbody.appendChild(tr);
    });

    document.getElementById("results-section").classList.remove("hidden");
}

function getTypeClass(type) {
    var map = {
        "Phone/Tablet": "type-phone",
        "Printer": "type-printer",
        "Router/Switch": "type-router",
        "Router/Gateway": "type-router",
        "Smart TV": "type-tv",
        "IoT Device": "type-iot",
        "Computer/Other": "type-computer",
        "This Device": "type-self"
    };
    return map[type] || "type-unknown";
}

function escapeHtml(text) {
    var div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
