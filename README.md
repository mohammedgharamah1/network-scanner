# Network Scanner

A local network scanner that discovers all devices connected to your Wi-Fi. It finds every device on your network and shows its IP address, MAC address, manufacturer, and device type (phone, laptop, printer, router, etc.).

Every scan is automatically saved to a local database. You can go back and view any past scan, or compare an old scan with the latest one to see which devices joined or left your network since then.

![Scan Results](screenshots/scan.png)

## How it works

When you click "Scan My Network", the app pings every IP address on your local subnet to wake up the devices. Then it reads your system's ARP table to grab the MAC address of each device that responded. Each MAC address is looked up against the IEEE OUI database to identify the manufacturer (Apple, Samsung, TP-Link, etc.), and the app guesses the device type based on that vendor.

Everything runs locally on your machine. No data is sent to any external server.

## Scan History

Every scan gets saved to a local SQLite database. The history section shows all your past scans with timestamps and device counts. You can click "View" to see the full results of any past scan, or "Compare" to see what changed between that scan and your latest one.

![Scan History](screenshots/history.png)

## Compare Feature

The compare view highlights the difference between two scans. Devices that joined the network since the old scan show up in green, devices that left show up in red, and devices that stayed show as unchanged.

![Compare View](screenshots/compare.png)

## Tech

Python with Flask for the backend. The scanning uses a ping sweep with concurrent threads followed by ARP table reading — no sudo required. mac-vendor-lookup resolves MAC addresses to manufacturer names using the IEEE database. Scan history is stored in SQLite. The frontend is plain HTML, CSS, and JavaScript.

## How to run it

Clone the repo and set up the virtual environment:

```bash
git clone https://github.com/mohammedgharamah1/network-scanner.git
cd network-scanner
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Start the server:

```bash
python3 app.py
```

Open http://127.0.0.1:8080 in your browser and click "Scan My Network".

## What it shows

For each device on your network you get the IP address, MAC address, hardware vendor (Apple, Samsung, TP-Link, etc.), and a device type classification based on the vendor. Your own device is highlighted in the list. Devices using Private Wi-Fi (randomized MAC) are identified as phones or tablets.
