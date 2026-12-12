import platform
import re
import shutil
import subprocess
from pathlib import Path


def run_command(command):
    # Return empty output if a platform command is missing or times out.
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=4, errors="replace"
        )
        return result.stdout if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def get_network_info():
    system = platform.system().lower()
    info = {"connection": "Unknown", "ssid": None, "signal_percent": None, "signal_dbm": None}

    if system == "windows":
        output = run_command(["netsh", "wlan", "show", "interfaces"])
        for line in output.splitlines():
            if re.match(r"\s*SSID\s*:", line) and "BSSID" not in line:
                info["ssid"] = line.split(":", 1)[1].strip() or None
            if re.match(r"\s*Signal\s*:", line):
                match = re.search(r"(\d+)%", line)
                if match:
                    info["signal_percent"] = int(match.group(1))

    elif system == "linux" and shutil.which("nmcli"):
        output = run_command(["nmcli", "-t", "-f", "ACTIVE,SSID,SIGNAL", "dev", "wifi"])
        for line in output.splitlines():
            if line.startswith("yes:"):
                parts = line.split(":")
                if len(parts) >= 3:
                    info["ssid"] = parts[1] or None
                    try:
                        info["signal_percent"] = int(parts[2])
                    except ValueError:
                        pass
                break

    elif system == "darwin":
        airport = "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport"
        if Path(airport).exists():
            output = run_command([airport, "-I"])
            for line in output.splitlines():
                if " SSID:" in line:
                    info["ssid"] = line.split(":", 1)[1].strip() or None
                if " agrCtlRSSI:" in line:
                    match = re.search(r"-?\d+", line.split(":", 1)[1])
                    if match:
                        info["signal_dbm"] = int(match.group())

    if info["ssid"]:
        info["connection"] = "Wi-Fi"
    elif system in ("windows", "linux", "darwin"):
        info["connection"] = "Wi-Fi details unavailable"
    return info
