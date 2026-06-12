#!/usr/bin/env python3

"""
Author : ALIF101XL
License : MIT Indonesia 
Focus : eLearning - Study
Inspired : AnonSurf
AnonSurf Clone - Python3
Memaksa semua traffic melalui Tor network
Requires: tor, iptables, python3
Run as: sudo python3 anonsurf.py
"""

import os
import sys
import subprocess
import shutil
import time
import urllib.request
import json
import signal

# ─── COLORS ────────────────────────────────────────────────
R  = "\033[0;31m"
G  = "\033[0;32m"
Y  = "\033[1;33m"
C  = "\033[0;36m"
W  = "\033[1;37m"
B  = "\033[0;34m"
NC = "\033[0m"

# ─── CONFIG ────────────────────────────────────────────────
TOR_UID        = "debian-tor"          # user tor berjalan (cek: ps aux | grep tor)
TOR_PORT       = 9040                  # TransPort tor (transparent proxy)
TOR_DNS_PORT   = 5353                  # DNSPort tor
TOR_CONTROL    = 9051                  # ControlPort tor
LOOPBACK       = "127.0.0.0/8"
DNS_FILE       = "/etc/resolv.conf"
DNS_BACKUP     = "/etc/resolv.conf.anonsurf_bak"
TOR_RESOLV     = "nameserver 127.0.0.1"
NON_TOR_NETS   = [
    "192.168.0.0/16",
    "172.16.0.0/12",
    "10.0.0.0/8",
    "127.0.0.0/8",
    "224.0.0.0/4",
    "240.0.0.0/4",
]
TOR_TORRC      = "/etc/tor/torrc"
TOR_TORRC_BAK  = "/etc/tor/torrc.anonsurf_bak"

# ─── HELPERS ───────────────────────────────────────────────
def banner():
    print(f"""{R}
  █████╗ ███╗   ██╗ ██████╗ ███╗   ██╗███████╗██╗   ██╗██████╗ ███████╗
 ██╔══██╗████╗  ██║██╔═══██╗████╗  ██║██╔════╝██║   ██║██╔══██╗██╔════╝
 ███████║██╔██╗ ██║██║   ██║██╔██╗ ██║███████╗██║   ██║██████╔╝█████╗  
 ██╔══██║██║╚██╗██║██║   ██║██║╚██╗██║╚════██║██║   ██║██╔══██╗██╔══╝  
 ██║  ██║██║ ╚████║╚██████╔╝██║ ╚████║███████║╚██████╔╝██║  ██║██║     
 ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝     
{Y}              AUTHOR : ALIF101XL{NC}
{R}  ──────────────────────────────────────────────────────────────────{NC}
""")

def run(cmd, silent=False):
    """Jalankan shell command"""
    try:
        result = subprocess.run(
            cmd, shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        if not silent and result.stdout:
            print(result.stdout.strip())
        return result.returncode == 0
    except Exception as e:
        print(f"{R}[-] Error: {e}{NC}")
        return False

def check_root():
    if os.geteuid() != 0:
        print(f"{R}[-] Script ini harus dijalankan sebagai ROOT!{NC}")
        print(f"{Y}    sudo python3 anonsurf.py{NC}")
        sys.exit(1)

def check_dependencies():
    deps = ["tor", "iptables", "ip"]
    missing = []
    for dep in deps:
        if not shutil.which(dep):
            missing.append(dep)
    if missing:
        print(f"{R}[-] Dependencies tidak ditemukan: {', '.join(missing)}{NC}")
        print(f"{Y}    Install: sudo apt install tor iptables iproute2 -y{NC}")
        sys.exit(1)
    print(f"{G}[+] Semua dependencies tersedia.{NC}")

def get_tor_uid():
    """Dapatkan UID user tor"""
    global TOR_UID
    try:
        import pwd
        for name in ["debian-tor", "tor", "_tor"]:
            try:
                uid = pwd.getpwnam(name).pw_uid
                TOR_UID = name
                return uid
            except KeyError:
                continue
        # fallback: cari dari proses tor
        result = subprocess.run(
            "ps aux | grep '[t]or ' | awk '{print $1}' | head -1",
            shell=True, capture_output=True, text=True
        )
        uname = result.stdout.strip()
        if uname:
            TOR_UID = uname
            return pwd.getpwnam(uname).pw_uid
    except Exception:
        pass
    return None

def get_public_ip():
    """Ambil IP publik saat ini"""
    services = [
        "https://api.ipify.org?format=json",
        "https://httpbin.org/ip",
    ]
    for url in services:
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                data = json.loads(r.read().decode())
                return data.get("ip") or data.get("origin", "Unknown")
        except Exception:
            continue
    return "Tidak dapat terhubung"

def is_tor_running():
    result = subprocess.run(
        "systemctl is-active tor 2>/dev/null || pgrep -x tor",
        shell=True, capture_output=True, text=True
    )
    return result.returncode == 0

def is_anonsurf_active():
    """Cek apakah iptables rule anonsurf aktif"""
    result = subprocess.run(
        "iptables -t nat -L OUTPUT 2>/dev/null | grep -q 'REDIRECT'",
        shell=True
    )
    return result.returncode == 0

# ─── TORRC SETUP ───────────────────────────────────────────
def setup_torrc():
    """Konfigurasi /etc/tor/torrc untuk transparent proxy"""
    torrc_content = f"""
## AnonSurf Torrc Configuration
VirtualAddrNetworkIPv4 10.192.0.0/10
AutomapHostsOnResolve 1
TransPort {TOR_PORT}
DNSPort {TOR_DNS_PORT}
ControlPort {TOR_CONTROL}
"""
    # Backup original
    if os.path.exists(TOR_TORRC) and not os.path.exists(TOR_TORRC_BAK):
        shutil.copy2(TOR_TORRC, TOR_TORRC_BAK)
        print(f"{C}[*] Torrc di-backup ke {TOR_TORRC_BAK}{NC}")

    # Baca torrc yang ada dan append jika belum ada config ini
    existing = ""
    if os.path.exists(TOR_TORRC):
        with open(TOR_TORRC, "r") as f:
            existing = f.read()

    if f"TransPort {TOR_PORT}" not in existing:
        with open(TOR_TORRC, "a") as f:
            f.write(torrc_content)
        print(f"{G}[+] Torrc dikonfigurasi untuk transparent proxy.{NC}")
    else:
        print(f"{C}[*] Torrc sudah dikonfigurasi.{NC}")

def restore_torrc():
    """Restore torrc ke kondisi semula"""
    if os.path.exists(TOR_TORRC_BAK):
        shutil.copy2(TOR_TORRC_BAK, TOR_TORRC)
        os.remove(TOR_TORRC_BAK)
        print(f"{G}[+] Torrc di-restore.{NC}")

# ─── DNS PROTECTION ────────────────────────────────────────
def set_tor_dns():
    """Redirect DNS ke Tor untuk cegah DNS leak"""
    if os.path.exists(DNS_FILE) and not os.path.exists(DNS_BACKUP):
        shutil.copy2(DNS_FILE, DNS_BACKUP)
        print(f"{C}[*] resolv.conf di-backup.{NC}")

    # Buat immutable dulu biar tidak dioverwrite
    run("chattr -i /etc/resolv.conf 2>/dev/null", silent=True)
    with open(DNS_FILE, "w") as f:
        f.write("# AnonSurf DNS - Tor\n")
        f.write(f"{TOR_RESOLV}\n")
    run("chattr +i /etc/resolv.conf 2>/dev/null", silent=True)
    print(f"{G}[+] DNS dialihkan ke Tor (127.0.0.1).{NC}")

def restore_dns():
    """Restore DNS ke kondisi semula"""
    run("chattr -i /etc/resolv.conf 2>/dev/null", silent=True)
    if os.path.exists(DNS_BACKUP):
        shutil.copy2(DNS_BACKUP, DNS_FILE)
        os.remove(DNS_BACKUP)
        print(f"{G}[+] DNS di-restore.{NC}")
    else:
        # Fallback ke Google DNS
        with open(DNS_FILE, "w") as f:
            f.write("nameserver 8.8.8.8\nnameserver 1.1.1.1\n")
        print(f"{Y}[*] DNS di-restore ke Google/Cloudflare (backup tidak ada).{NC}")

# ─── IPTABLES RULES ────────────────────────────────────────
def set_iptables():
    """
    Setup iptables untuk transparent proxy ke Tor
    Semua TCP/UDP dialihkan ke Tor kecuali:
    - Traffic dari user tor sendiri
    - Local network (LAN)
    - Loopback
    """
    uid_info = get_tor_uid()
    print(f"{C}[*] Tor berjalan sebagai user: {TOR_UID}{NC}")

    # Flush rules yang ada
    run("iptables -F", silent=True)
    run("iptables -t nat -F", silent=True)
    run("iptables -t nat -X", silent=True)

    # ── NAT TABLE (redirect traffic ke Tor) ──
    # Izinkan traffic dari tor sendiri agar tidak loop
    run(f"iptables -t nat -A OUTPUT -m owner --uid-owner {TOR_UID} -j RETURN", silent=True)

    # Izinkan loopback
    run(f"iptables -t nat -A OUTPUT -o lo -j RETURN", silent=True)

    # Izinkan koneksi ke local network (jangan redirect LAN)
    for net in NON_TOR_NETS:
        run(f"iptables -t nat -A OUTPUT -d {net} -j RETURN", silent=True)

    # Redirect DNS (port 53) ke Tor DNS port
    run(f"iptables -t nat -A OUTPUT -p udp --dport 53 -j REDIRECT --to-ports {TOR_DNS_PORT}", silent=True)
    run(f"iptables -t nat -A OUTPUT -p tcp --dport 53 -j REDIRECT --to-ports {TOR_DNS_PORT}", silent=True)

    # Redirect semua TCP ke TransPort Tor
    run(f"iptables -t nat -A OUTPUT -p tcp --syn -j REDIRECT --to-ports {TOR_PORT}", silent=True)

    # ── FILTER TABLE (DROP non-Tor traffic) ──
    # Drop traffic tor user sendiri ke localhost (cegah loop)
    run(f"iptables -A OUTPUT -m state --state ESTABLISHED,RELATED -j ACCEPT", silent=True)
    run(f"iptables -A OUTPUT -m owner --uid-owner {TOR_UID} -j ACCEPT", silent=True)
    run(f"iptables -A OUTPUT -o lo -j ACCEPT", silent=True)

    for net in NON_TOR_NETS:
        run(f"iptables -A OUTPUT -d {net} -j ACCEPT", silent=True)

    # Drop semua traffic yang tidak melalui Tor
    run(f"iptables -A OUTPUT -p tcp --dport 443 -j ACCEPT", silent=True)
    run(f"iptables -A OUTPUT -j DROP", silent=True)

    print(f"{G}[+] iptables rules aktif — semua traffic diarahkan ke Tor.{NC}")

def flush_iptables():
    """Hapus semua iptables rules (restore ke default)"""
    run("iptables -F", silent=True)
    run("iptables -t nat -F", silent=True)
    run("iptables -t nat -X", silent=True)
    run("iptables -P INPUT ACCEPT", silent=True)
    run("iptables -P FORWARD ACCEPT", silent=True)
    run("iptables -P OUTPUT ACCEPT", silent=True)
    print(f"{G}[+] iptables di-flush, traffic kembali normal.{NC}")

# ─── TOR SERVICE ───────────────────────────────────────────
def start_tor():
    print(f"{C}[*] Memulai Tor service...{NC}")
    ok = run("systemctl start tor 2>/dev/null || service tor start 2>/dev/null")
    time.sleep(3)
    if is_tor_running():
        print(f"{G}[+] Tor berhasil berjalan!{NC}")
        return True
    print(f"{R}[-] Tor gagal start!{NC}")
    return False

def stop_tor():
    run("systemctl stop tor 2>/dev/null || service tor stop 2>/dev/null", silent=True)
    print(f"{G}[+] Tor service dihentikan.{NC}")

def restart_tor():
    """Restart tor untuk mendapat sirkuit baru (IP baru)"""
    print(f"{C}[*] Meminta sirkuit Tor baru...{NC}")
    run("systemctl reload tor 2>/dev/null || pkill -HUP tor 2>/dev/null", silent=True)
    time.sleep(2)
    print(f"{G}[+] Sirkuit baru diminta. IP akan berubah.{NC}")

# ─── MAIN ACTIONS ──────────────────────────────────────────
def start():
    print(f"\n{Y}[>>] MEMULAI ANONSURF...{NC}\n")
    check_dependencies()

    # Ambil IP sebelum
    print(f"{C}[*] IP saat ini (sebelum Tor):{NC}")
    ip_before = get_public_ip()
    print(f"    {W}{ip_before}{NC}\n")

    setup_torrc()

    if not start_tor():
        print(f"{R}[-] Gagal! Pastikan tor terinstall: sudo apt install tor{NC}")
        sys.exit(1)

    set_tor_dns()
    set_iptables()

    time.sleep(2)
    print(f"\n{C}[*] IP setelah Tor:{NC}")
    ip_after = get_public_ip()
    print(f"    {G}{ip_after}{NC}")

    if ip_before != ip_after:
        print(f"\n{G}[✓] ANONSURF AKTIF — Kamu anonim!{NC}")
    else:
        print(f"\n{Y}[!] IP belum berubah, mungkin Tor belum siap. Tunggu 10 detik...{NC}")

def stop():
    print(f"\n{Y}[>>] MENGHENTIKAN ANONSURF...{NC}\n")
    flush_iptables()
    restore_dns()
    restore_torrc()
    stop_tor()
    time.sleep(1)
    print(f"\n{C}[*] IP sekarang (setelah stop):{NC}")
    ip = get_public_ip()
    print(f"    {W}{ip}{NC}")
    print(f"\n{G}[✓] ANONSURF NONAKTIF — Traffic kembali normal.{NC}")

def status():
    print(f"\n{Y}[>>] STATUS ANONSURF{NC}\n")

    tor_status = is_tor_running()
    iptables_status = is_anonsurf_active()

    print(f"  Tor Service   : {G+'AKTIF'+NC if tor_status else R+'MATI'+NC}")
    print(f"  iptables Rule : {G+'AKTIF'+NC if iptables_status else R+'TIDAK ADA'+NC}")

    print(f"\n{C}[*] IP Publik saat ini:{NC}")
    ip = get_public_ip()
    print(f"    {W}{ip}{NC}")

    # Cek DNS
    dns_check = ""
    if os.path.exists(DNS_FILE):
        with open(DNS_FILE) as f:
            dns_check = f.read()
    if "127.0.0.1" in dns_check:
        print(f"\n  DNS           : {G}Tor DNS (aman dari leak){NC}")
    else:
        print(f"\n  DNS           : {R}DNS biasa (mungkin bocor!){NC}")

def change_ip():
    print(f"\n{Y}[>>] GANTI IP (Sirkuit Tor Baru)...{NC}\n")
    if not is_tor_running():
        print(f"{R}[-] AnonSurf tidak aktif!{NC}")
        return
    print(f"{C}[*] IP lama:{NC} {get_public_ip()}")
    restart_tor()
    time.sleep(3)
    print(f"{C}[*] IP baru:{NC} {G}{get_public_ip()}{NC}")

# ─── MENU ──────────────────────────────────────────────────
def interactive_menu():
    while True:
        print(f"""
{R}  ┌─────────────────────────────┐{NC}
{R}  │{Y}        MENU ANONSURF        {R}│{NC}
{R}  ├─────────────────────────────┤{NC}
{R}  │{NC}  {C}[1]{NC} Start  — Aktifkan Tor   {R}│{NC}
{R}  │{NC}  {C}[2]{NC} Stop   — Nonaktifkan     {R}│{NC}
{R}  │{NC}  {C}[3]{NC} Status — Cek kondisi     {R}│{NC}
{R}  │{NC}  {C}[4]{NC} Change IP               {R}│{NC}
{R}  │{NC}  {C}[0]{NC} Exit                    {R}│{NC}
{R}  └─────────────────────────────┘{NC}""")
        choice = input(f"\n{W}Pilih: {NC}").strip()
        if   choice == "1": start()
        elif choice == "2": stop()
        elif choice == "3": status()
        elif choice == "4": change_ip()
        elif choice == "0":
            print(f"\n{R}Pastikan stop dulu sebelum keluar!{NC}\n")
            break
        else:
            print(f"{R}[-] Pilihan tidak valid!{NC}")

# ─── CLI ARGS ──────────────────────────────────────────────
def handle_signal(sig, frame):
    print(f"\n{Y}[!] Interrupted. Stopping AnonSurf...{NC}")
    stop()
    sys.exit(0)

if __name__ == "__main__":
    signal.signal(signal.SIGINT, handle_signal)
    banner()
    check_root()

    args = sys.argv[1:] if len(sys.argv) > 1 else []

    if not args:
        interactive_menu()
    elif args[0] == "start":   start()
    elif args[0] == "stop":    stop()
    elif args[0] == "status":  status()
    elif args[0] == "myip":
        print(f"\n{C}IP Publik:{NC} {W}{get_public_ip()}{NC}\n")
    elif args[0] == "changeip": change_ip()
    else:
        print(f"{Y}Usage: sudo python3 anonsurf.py [start|stop|status|myip|changeip]{NC}")
