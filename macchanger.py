#!/usr/bin/env python3

"""
Author : ALIF101XL
License : MIT Indonesia 
Focus : eLearning - Study
Inspired : Macchanger
MAC Changer Clone - Python3
Mengubah MAC Address network interface
Requires: python3, iproute2
Run as: sudo python3 macchanger.py
"""

import os
import sys
import re
import random
import subprocess
import json
import time

# ─── COLORS ────────────────────────────────────────────────
R  = "\033[0;31m"
G  = "\033[0;32m"
Y  = "\033[1;33m"
C  = "\033[0;36m"
W  = "\033[1;37m"
M  = "\033[0;35m"
NC = "\033[0m"

# ─── DATABASE OUI (Vendor Prefix) ──────────────────────────
# Format: "XX:XX:XX" -> "Vendor Name"
# Subset dari database IEEE OUI
OUI_DATABASE = {
    "00:00:0C": "Cisco Systems",
    "00:0A:95": "Apple Inc.",
    "00:1A:2B": "Cisco-Linksys",
    "00:50:56": "VMware",
    "00:1B:63": "Apple Inc.",
    "00:16:CB": "Apple Inc.",
    "00:17:F2": "Apple Inc.",
    "00:19:E3": "Apple Inc.",
    "00:1C:B3": "Apple Inc.",
    "00:1D:4F": "Apple Inc.",
    "00:1E:52": "Apple Inc.",
    "00:1F:5B": "Apple Inc.",
    "00:21:E9": "Apple Inc.",
    "00:22:41": "Apple Inc.",
    "00:23:12": "Apple Inc.",
    "00:23:32": "Apple Inc.",
    "00:23:6C": "Apple Inc.",
    "00:24:36": "Apple Inc.",
    "00:25:00": "Apple Inc.",
    "00:25:4B": "Apple Inc.",
    "00:25:BC": "Apple Inc.",
    "00:26:4A": "Apple Inc.",
    "00:26:B9": "Apple Inc.",
    "00:26:BB": "Apple Inc.",
    "00:50:F2": "Microsoft",
    "00:03:FF": "Microsoft",
    "00:12:5A": "Microsoft",
    "00:15:5D": "Microsoft Hyper-V",
    "28:CF:E9": "Apple Inc.",
    "3C:07:54": "Apple Inc.",
    "40:6C:8F": "Apple Inc.",
    "44:FB:42": "Apple Inc.",
    "48:43:7C": "Apple Inc.",
    "4C:74:03": "Apple Inc.",
    "50:EA:D6": "Apple Inc.",
    "54:26:96": "Apple Inc.",
    "60:33:4B": "Apple Inc.",
    "64:20:0C": "Apple Inc.",
    "68:09:27": "Apple Inc.",
    "6C:40:08": "Apple Inc.",
    "70:56:81": "Apple Inc.",
    "74:E2:F5": "Apple Inc.",
    "78:6C:1C": "Apple Inc.",
    "7C:6D:62": "Apple Inc.",
    "80:EA:96": "Apple Inc.",
    "84:38:35": "Apple Inc.",
    "88:1F:A1": "Apple Inc.",
    "8C:2D:AA": "Apple Inc.",
    "8C:7B:9D": "Apple Inc.",
    "90:27:E4": "Apple Inc.",
    "90:B2:1F": "Apple Inc.",
    "98:01:A7": "Apple Inc.",
    "9C:35:EB": "Apple Inc.",
    "A4:5E:60": "Apple Inc.",
    "A8:20:66": "Apple Inc.",
    "A8:FA:D8": "Apple Inc.",
    "AC:87:A3": "Apple Inc.",
    "B0:65:BD": "Apple Inc.",
    "B0:9F:BA": "Apple Inc.",
    "B4:18:D1": "Apple Inc.",
    "B8:09:8A": "Apple Inc.",
    "B8:C7:5D": "Apple Inc.",
    "BC:3B:AF": "Apple Inc.",
    "BC:6C:21": "Apple Inc.",
    "C4:2C:03": "Apple Inc.",
    "C8:1E:E7": "Apple Inc.",
    "CC:08:E0": "Apple Inc.",
    "D0:25:98": "Apple Inc.",
    "D4:61:9D": "Apple Inc.",
    "D8:30:62": "Apple Inc.",
    "DC:2B:2A": "Apple Inc.",
    "E0:AC:CB": "Apple Inc.",
    "E4:CE:8F": "Apple Inc.",
    "E8:04:0B": "Apple Inc.",
    "EC:35:86": "Apple Inc.",
    "F0:99:BF": "Apple Inc.",
    "F4:1B:A1": "Apple Inc.",
    "F8:1E:DF": "Apple Inc.",
    "00:1A:11": "Google",
    "F4:F5:D8": "Google",
    "94:EB:2C": "Google",
    "00:1D:7E": "Cisco-Linksys",
    "00:21:29": "Cisco-Linksys",
    "00:22:6B": "Cisco-Linksys",
    "00:25:9C": "Cisco-Linksys",
    "C0:C1:C0": "Cisco-Linksys",
    "00:0F:B5": "Netgear",
    "00:14:6C": "Netgear",
    "00:18:4D": "Netgear",
    "00:1B:2F": "Netgear",
    "00:1E:2A": "Netgear",
    "00:1F:33": "Netgear",
    "00:22:3F": "Netgear",
    "00:24:B2": "Netgear",
    "00:26:F2": "Netgear",
    "10:0D:7F": "Netgear",
    "10:DA:43": "Netgear",
    "2C:B0:5D": "Netgear",
    "30:46:9A": "Netgear",
    "44:94:FC": "Netgear",
    "4C:60:DE": "Netgear",
    "6C:B0:CE": "Netgear",
    "84:1B:5E": "Netgear",
    "A0:21:B7": "Netgear",
    "B0:39:56": "Netgear",
    "C0:3F:0E": "Netgear",
    "C4:3D:C7": "Netgear",
    "E0:91:F5": "Netgear",
    "E4:F4:C6": "Netgear",
    "00:0C:29": "VMware",
    "00:05:69": "VMware",
    "00:50:56": "VMware",
    "08:00:27": "VirtualBox",
    "52:54:00": "QEMU/KVM",
    "00:16:3E": "Xen",
    "00:1A:4B": "Intel",
    "00:1B:21": "Intel",
    "00:1C:C0": "Intel",
    "00:1D:E0": "Intel",
    "00:1E:64": "Intel",
    "00:1E:67": "Intel",
    "00:21:6A": "Intel",
    "00:22:FB": "Intel",
    "00:23:14": "Intel",
    "00:24:D6": "Intel",
    "00:27:10": "Intel",
    "00:15:17": "Intel",
    "8C:EC:4B": "Intel",
    "A0:88:B4": "Intel",
    "F4:06:69": "Intel",
    "00:26:55": "Samsung",
    "00:23:D6": "Samsung",
    "BC:20:A4": "Samsung",
    "54:88:0E": "Samsung",
    "A0:07:98": "Samsung",
    "00:21:19": "Samsung",
    "E8:50:8B": "Samsung",
    "30:CD:A7": "Samsung",
    "8C:71:F8": "Samsung",
    "CC:07:AB": "Samsung",
}

# ─── HELPERS ───────────────────────────────────────────────
def banner():
    print(f"""{M}
 ███╗   ███╗ █████╗  ██████╗ ██████╗██╗  ██╗ █████╗ ███╗   ██╗ ██████╗ ███████╗██████╗ 
 ████╗ ████║██╔══██╗██╔════╝██╔════╝██║  ██║██╔══██╗████╗  ██║██╔════╝ ██╔════╝██╔══██╗
 ██╔████╔██║███████║██║     ██║     ███████║███████║██╔██╗ ██║██║  ███╗█████╗  ██████╔╝
 ██║╚██╔╝██║██╔══██║██║     ██║     ██╔══██║██╔══██║██║╚██╗██║██║   ██║██╔══╝  ██╔══██╗
 ██║ ╚═╝ ██║██║  ██║╚██████╗╚██████╗██║  ██║██║  ██║██║ ╚████║╚██████╔╝███████╗██║  ██║
 ╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝
{Y}                     AUTHOR : ALIF101XL{NC}
{M}  ─────────────────────────────────────────────────────────────────────────────────{NC}
""")

def check_root():
    if os.geteuid() != 0:
        print(f"{R}[-] Harus dijalankan sebagai ROOT!{NC}")
        print(f"{Y}    sudo python3 macchanger.py{NC}")
        sys.exit(1)

def run(cmd, silent=False):
    try:
        result = subprocess.run(
            cmd, shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if not silent and result.stdout:
            return result.stdout.strip()
        return result.returncode == 0 if silent else result.stdout.strip()
    except Exception as e:
        return ""

def get_interfaces():
    """Dapatkan semua network interface"""
    interfaces = []
    try:
        # Cara 1: via /sys/class/net
        for iface in os.listdir("/sys/class/net"):
            if iface != "lo":  # skip loopback
                interfaces.append(iface)
    except Exception:
        # Cara 2: via ip link
        output = run("ip link show")
        for line in output.splitlines():
            m = re.match(r"^\d+:\s+(\w+):", line)
            if m and m.group(1) != "lo":
                interfaces.append(m.group(1))
    return sorted(set(interfaces))

def get_mac(interface):
    """Baca MAC address saat ini dari interface"""
    # Cara 1: via /sys/class/net
    mac_path = f"/sys/class/net/{interface}/address"
    if os.path.exists(mac_path):
        with open(mac_path) as f:
            return f.read().strip().upper()
    # Cara 2: via ip link
    output = run(f"ip link show {interface}")
    m = re.search(r"link/ether\s+([\da-f:]+)", output, re.IGNORECASE)
    if m:
        return m.group(1).upper()
    return None

def get_permanent_mac(interface):
    """Baca MAC address hardware asli (permanen)"""
    # Cara 1: ethtool
    output = run(f"ethtool -P {interface} 2>/dev/null")
    m = re.search(r"Permanent address:\s+([\da-fA-F:]+)", output)
    if m:
        return m.group(1).upper()
    # Cara 2: dari file sysfs
    path = f"/sys/class/net/{interface}/perm_address"
    if os.path.exists(path):
        with open(path) as f:
            mac = f.read().strip().upper()
            if mac and mac != "00:00:00:00:00:00":
                return mac
    return None

def validate_mac(mac):
    """Validasi format MAC address"""
    pattern = r"^([0-9A-Fa-f]{2}[:\-]){5}([0-9A-Fa-f]{2})$"
    return bool(re.match(pattern, mac))

def normalize_mac(mac):
    """Normalisasi MAC ke format XX:XX:XX:XX:XX:XX uppercase"""
    mac = mac.replace("-", ":").replace(".", ":").upper()
    if len(mac) == 12:  # tanpa separator
        mac = ":".join(mac[i:i+2] for i in range(0, 12, 2))
    return mac

def lookup_vendor(mac):
    """Cari vendor berdasarkan OUI (3 byte pertama)"""
    oui = mac[:8].upper()
    return OUI_DATABASE.get(oui, "Unknown Vendor")

def generate_random_mac(preserve_vendor=False, interface=None):
    """
    Generate MAC address acak
    - preserve_vendor: pertahankan OUI vendor asli
    - Bit ke-1 (LSB byte pertama) = 0 → Unicast
    - Bit ke-2 (LSB byte pertama) = 1 → Locally Administered
    """
    if preserve_vendor and interface:
        current = get_mac(interface)
        if current:
            # Pakai 3 byte pertama (OUI) dari MAC saat ini
            oui_bytes = current.split(":")[:3]
        else:
            oui_bytes = [f"{random.randint(0,255):02X}" for _ in range(3)]
    else:
        # Generate OUI acak dari database vendor yang ada
        oui = random.choice(list(OUI_DATABASE.keys()))
        oui_bytes = oui.split(":")

    # Generate 3 byte terakhir (NIC specific) secara acak
    nic_bytes = [f"{random.randint(0, 255):02X}" for _ in range(3)]

    # Set bit: Unicast (bit 0 = 0) + Locally Administered (bit 1 = 1)
    first_byte = int(oui_bytes[0], 16)
    first_byte = (first_byte & 0xFE) | 0x02  # Unicast + Locally Administered
    oui_bytes[0] = f"{first_byte:02X}"

    return ":".join(oui_bytes + nic_bytes)

def generate_vendor_mac(vendor_name):
    """Generate MAC dari vendor tertentu"""
    matches = {k: v for k, v in OUI_DATABASE.items()
               if vendor_name.lower() in v.lower()}
    if not matches:
        return None, None
    oui, vendor = random.choice(list(matches.items()))
    nic_bytes = [f"{random.randint(0, 255):02X}" for _ in range(3)]
    oui_bytes = oui.split(":")
    mac = ":".join(oui_bytes + nic_bytes)
    return mac, vendor

def set_mac(interface, new_mac):
    """
    Ubah MAC address interface
    1. Interface down
    2. Set MAC baru via ip link
    3. Interface up
    """
    new_mac = normalize_mac(new_mac)

    if not validate_mac(new_mac):
        print(f"{R}[-] Format MAC tidak valid: {new_mac}{NC}")
        return False

    print(f"{C}[*] Interface down: {interface}{NC}")
    ok_down = subprocess.run(
        f"ip link set {interface} down",
        shell=True, capture_output=True
    ).returncode == 0

    if not ok_down:
        print(f"{R}[-] Gagal matikan interface!{NC}")
        return False

    time.sleep(0.5)

    print(f"{C}[*] Setting MAC address baru...{NC}")
    result = subprocess.run(
        f"ip link set {interface} address {new_mac}",
        shell=True, capture_output=True, text=True
    )

    if result.returncode != 0:
        # Fallback: coba via macchanger jika ada
        result2 = subprocess.run(
            f"macchanger -m {new_mac} {interface}",
            shell=True, capture_output=True, text=True
        )
        if result2.returncode != 0:
            print(f"{R}[-] Gagal set MAC! Error: {result.stderr.strip()}{NC}")
            subprocess.run(f"ip link set {interface} up", shell=True, capture_output=True)
            return False

    print(f"{C}[*] Interface up: {interface}{NC}")
    subprocess.run(f"ip link set {interface} up",
                   shell=True, capture_output=True)
    time.sleep(1)

    # Verifikasi
    verify = get_mac(interface)
    if verify and verify.upper() == new_mac.upper():
        return True

    # Kadang perlu beberapa detik
    time.sleep(1)
    verify = get_mac(interface)
    return verify and verify.upper() == new_mac.upper()

def print_interface_info(interface):
    """Tampilkan informasi lengkap interface"""
    current_mac = get_mac(interface)
    perm_mac    = get_permanent_mac(interface)
    vendor_curr = lookup_vendor(current_mac) if current_mac else "?"
    vendor_perm = lookup_vendor(perm_mac) if perm_mac else "?"

    # Cek status interface
    status_path = f"/sys/class/net/{interface}/operstate"
    status = "unknown"
    if os.path.exists(status_path):
        with open(status_path) as f:
            status = f.read().strip()

    print(f"""
  {W}Interface  :{NC} {C}{interface}{NC}
  {W}Status     :{NC} {G if status=='up' else R}{status}{NC}
  {W}MAC Saat ini:{NC} {Y}{current_mac or 'N/A'}{NC}
  {W}Vendor     :{NC} {vendor_curr}
  {W}MAC Asli   :{NC} {perm_mac or 'Tidak terdeteksi'}
  {W}Vendor Asli:{NC} {vendor_perm}""")

# ─── MENU ACTIONS ──────────────────────────────────────────
def show_interfaces():
    """Tampilkan semua interface dan MAC mereka"""
    print(f"\n{Y}[*] NETWORK INTERFACES:{NC}")
    ifaces = get_interfaces()
    if not ifaces:
        print(f"{R}    Tidak ada interface ditemukan!{NC}")
        return
    for iface in ifaces:
        print_interface_info(iface)
    print()

def change_random():
    """Ganti MAC ke random"""
    print(f"\n{Y}[*] GANTI MAC ADDRESS (RANDOM){NC}")
    ifaces = get_interfaces()
    for i, iface in enumerate(ifaces, 1):
        print(f"  {C}[{i}]{NC} {iface}  —  {get_mac(iface)}")
    print(f"  {C}[0]{NC} Manual input interface")
    choice = input(f"\n{W}Pilih interface: {NC}").strip()

    if choice == "0":
        interface = input(f"{W}Nama interface: {NC}").strip()
    else:
        try:
            interface = ifaces[int(choice)-1]
        except (ValueError, IndexError):
            print(f"{R}[-] Pilihan tidak valid!{NC}"); return

    # Pilih mode random
    print(f"\n  {C}[1]{NC} Fully random (OUI vendor acak dari database)")
    print(f"  {C}[2]{NC} Preserve vendor (OUI sama, NIC bytes acak)")
    print(f"  {C}[3]{NC} Random dari vendor tertentu (Apple, Samsung, dll)")
    mode = input(f"{W}Mode [1/2/3]: {NC}").strip()

    if mode == "2":
        new_mac = generate_random_mac(preserve_vendor=True, interface=interface)
    elif mode == "3":
        vendor = input(f"{W}Nama vendor (contoh: Apple, Samsung, Intel): {NC}").strip()
        new_mac, matched = generate_vendor_mac(vendor)
        if not new_mac:
            print(f"{R}[-] Vendor '{vendor}' tidak ditemukan di database!{NC}")
            return
        print(f"{C}[*] Matched vendor: {matched}{NC}")
    else:
        new_mac = generate_random_mac()

    old_mac = get_mac(interface)
    print(f"\n{C}[*] MAC lama : {Y}{old_mac}{NC}")
    print(f"{C}[*] MAC baru : {G}{new_mac}{NC} ({lookup_vendor(new_mac)})")

    confirm = input(f"\n{W}Lanjutkan? (y/n): {NC}").strip().lower()
    if confirm != "y":
        print(f"{Y}[*] Dibatalkan.{NC}"); return

    if set_mac(interface, new_mac):
        actual = get_mac(interface)
        print(f"\n{G}[✓] MAC berhasil diubah!{NC}")
        print(f"    Before : {Y}{old_mac}{NC}")
        print(f"    After  : {G}{actual}{NC}")
    else:
        print(f"\n{R}[-] Gagal mengubah MAC!{NC}")

def change_manual():
    """Ganti MAC ke nilai manual"""
    print(f"\n{Y}[*] GANTI MAC ADDRESS (MANUAL){NC}")
    interface = input(f"{W}Interface: {NC}").strip()
    new_mac   = input(f"{W}MAC baru (contoh: AA:BB:CC:11:22:33): {NC}").strip()

    if not validate_mac(normalize_mac(new_mac)):
        print(f"{R}[-] Format MAC tidak valid!{NC}"); return

    new_mac   = normalize_mac(new_mac)
    old_mac   = get_mac(interface)

    print(f"\n{C}  Interface : {interface}{NC}")
    print(f"{C}  MAC lama  : {Y}{old_mac}{NC}")
    print(f"{C}  MAC baru  : {G}{new_mac}{NC} ({lookup_vendor(new_mac)})")

    confirm = input(f"\n{W}Lanjutkan? (y/n): {NC}").strip().lower()
    if confirm != "y":
        print(f"{Y}[*] Dibatalkan.{NC}"); return

    if set_mac(interface, new_mac):
        print(f"\n{G}[✓] MAC berhasil diubah ke {get_mac(interface)}{NC}")
    else:
        print(f"\n{R}[-] Gagal!{NC}")

def restore_mac():
    """Restore MAC ke hardware asli"""
    print(f"\n{Y}[*] RESTORE MAC KE ASLI{NC}")
    ifaces = get_interfaces()
    for i, iface in enumerate(ifaces, 1):
        print(f"  {C}[{i}]{NC} {iface}")
    choice = input(f"{W}Pilih interface: {NC}").strip()

    try:
        interface = ifaces[int(choice)-1]
    except (ValueError, IndexError):
        print(f"{R}[-] Pilihan tidak valid!{NC}"); return

    perm_mac = get_permanent_mac(interface)
    if not perm_mac:
        print(f"{R}[-] MAC asli tidak dapat dideteksi untuk {interface}.{NC}")
        print(f"{Y}[*] Coba restart network interface atau reboot.{NC}")
        return

    print(f"{C}[*] MAC asli terdeteksi: {Y}{perm_mac}{NC}")
    confirm = input(f"{W}Restore? (y/n): {NC}").strip().lower()
    if confirm != "y":
        return

    if set_mac(interface, perm_mac):
        print(f"{G}[✓] MAC berhasil di-restore ke {perm_mac}{NC}")
    else:
        print(f"{R}[-] Gagal restore!{NC}")

def list_vendors():
    """Tampilkan daftar vendor yang tersedia"""
    print(f"\n{Y}[*] VENDOR DATABASE ({len(OUI_DATABASE)} entries):{NC}\n")
    vendors = {}
    for oui, vendor in OUI_DATABASE.items():
        if vendor not in vendors:
            vendors[vendor] = []
        vendors[vendor].append(oui)
    for vendor in sorted(vendors.keys()):
        ouis = vendors[vendor]
        print(f"  {C}{vendor:<25}{NC} — {len(ouis)} OUI prefix")

# ─── MAIN MENU ─────────────────────────────────────────────
def interactive_menu():
    while True:
        print(f"""
{M}  ┌──────────────────────────────────┐{NC}
{M}  │{Y}         MENU MAC CHANGER         {M}│{NC}
{M}  ├──────────────────────────────────┤{NC}
{M}  │{NC}  {C}[1]{NC} Lihat semua interface & MAC  {M}│{NC}
{M}  │{NC}  {C}[2]{NC} Ganti MAC (Random)           {M}│{NC}
{M}  │{NC}  {C}[3]{NC} Ganti MAC (Manual)           {M}│{NC}
{M}  │{NC}  {C}[4]{NC} Restore MAC asli (hardware)  {M}│{NC}
{M}  │{NC}  {C}[5]{NC} Daftar vendor database       {M}│{NC}
{M}  │{NC}  {C}[0]{NC} Exit                         {M}│{NC}
{M}  └──────────────────────────────────┘{NC}""")
        choice = input(f"\n{W}Pilih: {NC}").strip()
        if   choice == "1": show_interfaces()
        elif choice == "2": change_random()
        elif choice == "3": change_manual()
        elif choice == "4": restore_mac()
        elif choice == "5": list_vendors()
        elif choice == "0": print(f"\n{M}Bye.{NC}\n"); break
        else: print(f"{R}[-] Pilihan tidak valid!{NC}")

# ─── CLI ARGS ──────────────────────────────────────────────
if __name__ == "__main__":
    banner()
    check_root()

    args = sys.argv[1:]

    if not args:
        interactive_menu()
    elif args[0] in ("-s", "--show"):
        show_interfaces()
    elif args[0] in ("-r", "--random") and len(args) >= 2:
        interface = args[1]
        new_mac = generate_random_mac()
        print(f"{C}[*] {interface}: {Y}{get_mac(interface)}{NC} → {G}{new_mac}{NC}")
        if set_mac(interface, new_mac):
            print(f"{G}[✓] Done: {get_mac(interface)}{NC}")
    elif args[0] in ("-m", "--mac") and len(args) >= 3:
        interface, new_mac = args[1], args[2]
        if set_mac(interface, new_mac):
            print(f"{G}[✓] Done: {get_mac(interface)}{NC}")
    elif args[0] in ("-p", "--permanent") and len(args) >= 2:
        interface = args[1]
        perm = get_permanent_mac(interface)
        print(f"Permanent MAC: {perm or 'N/A'}")
        if perm and set_mac(interface, perm):
            print(f"{G}[✓] Restored.{NC}")
    else:
        print(f"""
{Y}Usage:{NC}
  sudo python3 macchanger.py                    — Interactive menu
  sudo python3 macchanger.py -s                 — Show all interfaces
  sudo python3 macchanger.py -r eth0            — Random MAC for eth0
  sudo python3 macchanger.py -m eth0 AA:BB:..  — Set specific MAC
  sudo python3 macchanger.py -p eth0            — Restore permanent MAC
""")
