import socket
from scapy.all import ARP, Ether, srp
from mac_vendor_lookup import MacLookup


mac_lookup = MacLookup()


def get_network_range():
    """Detect local IP and return the /24 subnet range."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
    finally:
        s.close()

    # Convert to /24 range (e.g., 192.168.1.5 -> 192.168.1.0/24)
    parts = local_ip.split(".")
    parts[3] = "0"
    return ".".join(parts) + "/24", local_ip


def arp_scan(network_range):
    """Send ARP broadcast and collect responses."""
    arp = ARP(pdst=network_range)
    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = broadcast / arp

    answered, _ = srp(packet, timeout=3, verbose=False)

    devices = []
    for sent, received in answered:
        devices.append({
            "ip": received.psrc,
            "mac": received.hwsrc.upper()
        })

    return devices


def get_vendor(mac_address):
    """Look up the vendor name from a MAC address."""
    try:
        return mac_lookup.lookup(mac_address)
    except Exception:
        return "Unknown"


def classify_device(vendor):
    """Guess device type based on vendor name."""
    vendor_lower = vendor.lower()

    phone_keywords = ["apple", "samsung", "huawei", "xiaomi", "oneplus", "oppo",
                       "vivo", "realme", "motorola", "lg electronics", "sony mobile",
                       "google"]
    printer_keywords = ["hp", "hewlett", "canon", "epson", "brother", "lexmark",
                        "xerox", "ricoh", "kyocera"]
    network_keywords = ["cisco", "tp-link", "netgear", "d-link", "asus", "ubiquiti",
                        "aruba", "juniper", "mikrotik", "huawei technologies",
                        "zte", "linksys", "belkin", "stc", "mobily"]
    smart_tv_keywords = ["lg", "sony", "tcl", "hisense", "roku", "amazon"]
    iot_keywords = ["espressif", "tuya", "shenzhen", "sonoff", "nest"]

    for kw in printer_keywords:
        if kw in vendor_lower:
            return "Printer"

    for kw in network_keywords:
        if kw in vendor_lower:
            return "Router/Switch"

    for kw in iot_keywords:
        if kw in vendor_lower:
            return "IoT Device"

    for kw in smart_tv_keywords:
        if kw in vendor_lower:
            return "Smart TV"

    for kw in phone_keywords:
        if kw in vendor_lower:
            return "Phone/Tablet"

    if vendor == "Unknown":
        return "Unknown"

    return "Computer/Other"


def scan_network():
    """Run a full network scan and return device list."""
    network_range, local_ip = get_network_range()

    devices = arp_scan(network_range)

    results = []
    for device in devices:
        vendor = get_vendor(device["mac"])
        device_type = classify_device(vendor)

        is_self = device["ip"] == local_ip

        results.append({
            "ip": device["ip"],
            "mac": device["mac"],
            "vendor": vendor,
            "type": device_type,
            "is_self": is_self
        })

    # Sort: self first, then by IP
    results.sort(key=lambda d: (
        not d["is_self"],
        list(map(int, d["ip"].split(".")))
    ))

    return {
        "network": network_range,
        "device_count": len(results),
        "devices": results
    }
