import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "scans.db")


def get_db():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            network TEXT NOT NULL,
            device_count INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scan_id INTEGER NOT NULL,
            ip TEXT NOT NULL,
            mac TEXT NOT NULL,
            vendor TEXT,
            type TEXT,
            hostname TEXT,
            is_self INTEGER DEFAULT 0,
            FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE
        );
    """)
    conn.commit()
    conn.close()


def save_scan(data):
    """Save a scan and its devices to the database. Returns the scan ID."""
    conn = get_db()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor = conn.execute(
        "INSERT INTO scans (timestamp, network, device_count) VALUES (?, ?, ?)",
        (timestamp, data["network"], data["device_count"])
    )
    scan_id = cursor.lastrowid

    for device in data["devices"]:
        conn.execute(
            "INSERT INTO devices (scan_id, ip, mac, vendor, type, hostname, is_self) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                scan_id,
                device["ip"],
                device["mac"],
                device.get("vendor"),
                device.get("type"),
                device.get("hostname"),
                1 if device.get("is_self") else 0
            )
        )

    conn.commit()
    conn.close()
    return scan_id


def get_history():
    """Get all scans, newest first."""
    conn = get_db()
    rows = conn.execute(
        "SELECT id, timestamp, network, device_count FROM scans ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_scan(scan_id):
    """Get a full scan with its devices."""
    conn = get_db()

    scan = conn.execute(
        "SELECT id, timestamp, network, device_count FROM scans WHERE id = ?",
        (scan_id,)
    ).fetchone()

    if not scan:
        conn.close()
        return None

    devices = conn.execute(
        "SELECT ip, mac, vendor, type, hostname, is_self FROM devices WHERE scan_id = ? ORDER BY id",
        (scan_id,)
    ).fetchall()

    conn.close()

    result = dict(scan)
    result["devices"] = []
    for d in devices:
        device = dict(d)
        device["is_self"] = bool(device["is_self"])
        result["devices"].append(device)

    return result


def delete_scan(scan_id):
    """Delete a scan and its devices. Returns True if deleted."""
    conn = get_db()
    cursor = conn.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted
