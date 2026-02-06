import socket
import subprocess
import re
import concurrent.futures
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

    parts = local_ip.split(".")
    parts[3] = "0"
    return ".".join(parts) + "/24", local_ip


def get_gateway_ip():
    """Get the default gateway IP."""
    try:
        result = subprocess.run(
            ["netstat", "-nr"],
            capture_output=True, text=True
        )
        for line in result.stdout.split("\n"):
            if line.startswith("default"):
                parts = line.split()
                if len(parts) >= 2:
                    return parts[1]
    except Exception:
        pass
    return None


def ping_host(ip):
    """Ping a single host to populate the ARP cache."""
    try:
        subprocess.run(
            ["ping", "-c", "1", "-W", "1", ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2
        )
    except Exception:
        pass


def ping_sweep(network_range):
    """Ping all IPs in the subnet concurrently to populate the ARP cache."""
    base = network_range.replace("/24", "").rsplit(".", 1)[0]
    ips = [f"{base}.{i}" for i in range(1, 255)]

    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as executor:
        executor.map(ping_host, ips)


def normalize_mac(mac):
    """Normalize MAC address to XX:XX:XX:XX:XX:XX format (zero-padded)."""
    parts = mac.split(":")
    return ":".join(p.zfill(2) for p in parts).upper()


def is_private_mac(mac):
    """Check if MAC is locally administered (randomized/private)."""
    first_byte = int(mac.split(":")[0], 16)
    return bool(first_byte & 0x02)


def is_multicast_ip(ip):
    """Check if IP is a multicast address (224.0.0.0 - 239.255.255.255)."""
    first_octet = int(ip.split(".")[0])
    return 224 <= first_octet <= 239


def get_hostname(ip):
    """Try to resolve hostname for an IP."""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        if hostname != ip:
            return hostname
    except Exception:
        pass
    return None


def read_arp_table():
    """Read the system ARP table and return discovered devices."""
    result = subprocess.run(["arp", "-a"], capture_output=True, text=True)
    devices = []

    for line in result.stdout.strip().split("\n"):
        if "(incomplete)" in line:
            continue

        match = re.search(r"\((\d+\.\d+\.\d+\.\d+)\)\s+at\s+([0-9a-f:]+)", line, re.IGNORECASE)
        if match:
            ip = match.group(1)
            mac = normalize_mac(match.group(2))

            if mac == "FF:FF:FF:FF:FF:FF" or is_multicast_ip(ip):
                continue

            devices.append({"ip": ip, "mac": mac})

    return devices


def get_vendor(mac_address):
    """Look up the vendor name from a MAC address."""
    if is_private_mac(mac_address):
        return "Private MAC"

    try:
        return mac_lookup.lookup(mac_address)
    except Exception:
        return "Unknown"


def classify_device(vendor, ip, gateway_ip, is_self):
    """Guess device type based on vendor, IP, and context."""
    if is_self:
        return "This Device"

    if ip == gateway_ip:
        return "Router/Gateway"

    vendor_lower = vendor.lower()

    if vendor == "Private MAC":
        return "Phone/Tablet"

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
    gateway_ip = get_gateway_ip()

    ping_sweep(network_range)
    devices = read_arp_table()

    results = []
    seen_ips = set()
    for device in devices:
        if device["ip"] in seen_ips:
            continue
        seen_ips.add(device["ip"])

        is_self = device["ip"] == local_ip
        vendor = get_vendor(device["mac"])
        device_type = classify_device(vendor, device["ip"], gateway_ip, is_self)
        hostname = get_hostname(device["ip"])

        results.append({
            "ip": device["ip"],
            "mac": device["mac"],
            "vendor": vendor,
            "type": device_type,
            "hostname": hostname,
            "is_self": is_self
        })

    results.sort(key=lambda d: (
        not d["is_self"],
        list(map(int, d["ip"].split(".")))
    ))

    return {
        "network": network_range,
        "device_count": len(results),
        "devices": results
    }
