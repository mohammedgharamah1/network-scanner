async function startScan() {
    const btn = document.getElementById("scan-btn");
    const btnText = document.getElementById("btn-text");
    const btnLoading = document.getElementById("btn-loading");
    const resultsSection = document.getElementById("results-section");
    const errorSection = document.getElementById("error-section");
    const networkInfo = document.getElementById("network-info");
    const compareSection = document.getElementById("compare-section");

    // Reset
    resultsSection.classList.add("hidden");
    errorSection.classList.add("hidden");
    networkInfo.classList.add("hidden");
    compareSection.classList.add("hidden");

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
        loadHistory();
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
    if (text == null) return "—";
    var div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

// --- History ---

async function loadHistory() {
    try {
        const response = await fetch("/history");
        const scans = await response.json();
        const section = document.getElementById("history-section");
        const list = document.getElementById("history-list");

        if (scans.length === 0) {
            section.classList.add("hidden");
            return;
        }

        list.innerHTML = "";
        scans.forEach(function (scan, index) {
            var item = document.createElement("div");
            item.className = "history-item";

            var isLatest = index === 0;

            item.innerHTML =
                '<div class="history-info">' +
                    '<span class="history-time">' + escapeHtml(scan.timestamp) + '</span>' +
                    '<span class="history-details">' + scan.device_count + ' devices &middot; ' + escapeHtml(scan.network) + '</span>' +
                    (isLatest ? '<span class="history-badge">Latest</span>' : '') +
                '</div>' +
                '<div class="history-actions">' +
                    '<button class="hist-btn view-btn" onclick="viewScan(' + scan.id + ')">View</button>' +
                    (isLatest ? '' : '<button class="hist-btn compare-btn" onclick="compareScan(' + scan.id + ')">Compare</button>') +
                    '<button class="hist-btn delete-btn" onclick="deleteScan(' + scan.id + ')">Delete</button>' +
                '</div>';

            list.appendChild(item);
        });

        section.classList.remove("hidden");
    } catch (error) {
        // Silently fail — history is not critical
    }
}

async function viewScan(scanId) {
    try {
        const response = await fetch("/history/" + scanId);
        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        document.getElementById("compare-section").classList.add("hidden");
        renderResults(data);

        // Update header to show it's a past scan
        var badge = document.querySelector(".results-badge");
        badge.innerHTML = '<span class="badge-icon">&#128338;</span> Scan from ' + escapeHtml(data.timestamp);
        badge.style.color = "#0369a1";
        badge.querySelector(".badge-icon").style.background = "#0369a1";
    } catch (error) {
        alert("Failed to load scan");
    }
}

async function compareScan(scanId) {
    try {
        const response = await fetch("/compare/" + scanId);
        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        renderCompare(data);
    } catch (error) {
        alert("Failed to compare scans");
    }
}

function renderCompare(data) {
    var section = document.getElementById("compare-section");
    var info = document.getElementById("compare-info");
    var summary = document.getElementById("compare-summary");
    var tbody = document.getElementById("compare-table");

    info.textContent = data.old_scan.timestamp + "  vs  " + data.latest_scan.timestamp;

    var parts = [];
    if (data.summary.new > 0) {
        parts.push('<span class="summary-new">+ ' + data.summary.new + ' joined the network</span>');
    }
    if (data.summary.gone > 0) {
        parts.push('<span class="summary-gone">- ' + data.summary.gone + ' left the network</span>');
    }
    if (data.summary.same > 0) {
        parts.push('<span class="summary-same">' + data.summary.same + ' still connected</span>');
    }
    summary.innerHTML = parts.join("");

    tbody.innerHTML = "";
    data.devices.forEach(function (device) {
        var tr = document.createElement("tr");
        tr.className = "compare-" + device.status;

        var statusLabel = {"new": "+ Joined", "gone": "- Left", "same": "Still here"}[device.status];
        var statusClass = "status-" + device.status;

        tr.innerHTML =
            '<td><span class="status-badge ' + statusClass + '">' + statusLabel + '</span></td>' +
            "<td>" + escapeHtml(device.hostname) + "</td>" +
            "<td>" + escapeHtml(device.ip) + "</td>" +
            "<td>" + escapeHtml(device.mac) + "</td>" +
            "<td>" + escapeHtml(device.vendor) + "</td>" +
            '<td><span class="device-type ' + getTypeClass(device.type) + '">' + escapeHtml(device.type) + "</span></td>";

        tbody.appendChild(tr);
    });

    // Sort: new first, then gone, then same
    var rows = Array.from(tbody.rows);
    rows.sort(function (a, b) {
        var order = {"compare-new": 0, "compare-gone": 1, "compare-same": 2};
        return (order[a.className] || 3) - (order[b.className] || 3);
    });
    rows.forEach(function (row) { tbody.appendChild(row); });

    section.classList.remove("hidden");
    section.scrollIntoView({behavior: "smooth", block: "start"});
}

function closeCompare() {
    document.getElementById("compare-section").classList.add("hidden");
}

async function deleteScan(scanId) {
    if (!confirm("Delete this scan?")) return;

    try {
        const response = await fetch("/history/" + scanId + "/delete", {method: "POST"});
        const data = await response.json();

        if (data.error) {
            alert(data.error);
            return;
        }

        loadHistory();
    } catch (error) {
        alert("Failed to delete scan");
    }
}

// Load history on page load
document.addEventListener("DOMContentLoaded", loadHistory);
