from flask import Flask, render_template, jsonify
from scanner import scan_network
from database import init_db, save_scan, get_history, get_scan, delete_scan

app = Flask(__name__)
init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/scan")
def scan():
    try:
        results = scan_network()
        scan_id = save_scan(results)
        results["scan_id"] = scan_id
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history")
def history():
    return jsonify(get_history())


@app.route("/history/<int:scan_id>")
def history_detail(scan_id):
    result = get_scan(scan_id)
    if not result:
        return jsonify({"error": "Scan not found"}), 404
    return jsonify(result)


@app.route("/history/<int:scan_id>/delete", methods=["POST"])
def history_delete(scan_id):
    if delete_scan(scan_id):
        return jsonify({"success": True})
    return jsonify({"error": "Scan not found"}), 404


@app.route("/compare/<int:scan_id>")
def compare(scan_id):
    """Compare an old scan with the latest scan."""
    old_scan = get_scan(scan_id)
    if not old_scan:
        return jsonify({"error": "Scan not found"}), 404

    all_scans = get_history()
    if not all_scans:
        return jsonify({"error": "No scans available"}), 404

    latest_id = all_scans[0]["id"]
    if latest_id == scan_id:
        return jsonify({"error": "This is already the latest scan"}), 400

    latest_scan = get_scan(latest_id)

    old_macs = {d["mac"] for d in old_scan["devices"]}
    new_macs = {d["mac"] for d in latest_scan["devices"]}

    added_macs = new_macs - old_macs
    removed_macs = old_macs - new_macs
    same_macs = new_macs & old_macs

    devices = []
    for d in latest_scan["devices"]:
        entry = dict(d)
        if d["mac"] in added_macs:
            entry["status"] = "new"
        else:
            entry["status"] = "same"
        devices.append(entry)

    for d in old_scan["devices"]:
        if d["mac"] in removed_macs:
            entry = dict(d)
            entry["status"] = "gone"
            devices.append(entry)

    return jsonify({
        "old_scan": {"id": old_scan["id"], "timestamp": old_scan["timestamp"]},
        "latest_scan": {"id": latest_scan["id"], "timestamp": latest_scan["timestamp"]},
        "summary": {
            "new": len(added_macs),
            "gone": len(removed_macs),
            "same": len(same_macs)
        },
        "devices": devices
    })


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=8080)
