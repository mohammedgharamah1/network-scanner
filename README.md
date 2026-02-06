# Network Scanner

A local network scanner that discovers all devices connected to your WiFi. It sends an ARP broadcast across your subnet and maps out every device it finds — showing the IP address, MAC address, manufacturer, and what type of device it likely is (phone, printer, router, etc.).

The vendor identification works offline using the IEEE OUI database, so no data leaves your machine. The whole thing runs locally through a Flask web interface.

## Tech

Python with Flask for the backend. Scapy handles the ARP scanning at Layer 2, and mac-vendor-lookup resolves MAC addresses to manufacturer names using the IEEE database. The frontend is plain HTML/CSS/JS.

## How to run it

Clone the repo and run the setup script:

```bash
chmod +x setup.sh
./setup.sh
```

Then start the app (requires sudo for raw socket access):

```bash
sudo venv/bin/python3 app.py
```

Open http://127.0.0.1:5000 in your browser and click "Scan Network".

## What it shows

For each device on your network, you get the IP address, MAC address, hardware vendor (Apple, Samsung, TP-Link, etc.), and a device type classification based on the vendor. It also highlights which device is yours in the list.
