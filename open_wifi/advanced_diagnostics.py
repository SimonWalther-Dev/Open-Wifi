"""Optional advanced diagnostics for the user's own active connection.

Network tests are opt-in, bounded in size, and never scan other devices.
"""
import json
import platform
import statistics
import time
import urllib.request
from datetime import datetime, timezone

from open_wifi.diagnostics import ping_host


DOWNLOAD_URL = "https://speed.cloudflare.com/__down?bytes=8000000"
UPLOAD_URL = "https://speed.cloudflare.com/__up"


def run_speed_test():
    """Measure capped download and upload throughput using Cloudflare's public test endpoint."""
    result = {"download_mbps": None, "upload_mbps": None, "status": "error"}
    try:
        request = urllib.request.Request(
            DOWNLOAD_URL, headers={"User-Agent": "OpenWifi/0.2"}
        )
        start = time.perf_counter()
        total = 0
        with urllib.request.urlopen(request, timeout=20) as response:
            while total < 8_000_000:
                chunk = response.read(min(65536, 8_000_000 - total))
                if not chunk:
                    break
                total += len(chunk)
        elapsed = time.perf_counter() - start
        if total < 100_000 or elapsed <= 0:
            return result
        result["download_mbps"] = round(total * 8 / elapsed / 1_000_000, 2)

        payload = b"0" * 1_000_000
        upload_request = urllib.request.Request(
            UPLOAD_URL, data=payload, method="POST",
            headers={"User-Agent": "OpenWifi/0.2", "Content-Type": "application/octet-stream"}
        )
        start = time.perf_counter()
        with urllib.request.urlopen(upload_request, timeout=20) as response:
            response.read(1024)
        elapsed = time.perf_counter() - start
        if elapsed > 0:
            result["upload_mbps"] = round(len(payload) * 8 / elapsed / 1_000_000, 2)
        result["status"] = "ok" if result["upload_mbps"] is not None else "partial"
        result["download_bytes"] = total
        result["upload_bytes"] = len(payload)
        return result
    except Exception as exc:
        result["error"] = str(exc)[:180]
        result["status"] = "error"
        return result


def build_smart_analysis(ping, network, load=None, speed=None):
    """Explain measured symptoms without claiming certainty about their cause."""
    findings = []
    avg = ping.get("avg_ms")
    loss = ping.get("loss_percent")
    jitter = ping.get("jitter_ms")
    signal = network.get("signal_percent")

    if avg is None:
        findings.append(("warning", "Ping target did not respond. ICMP may be filtered; test another host before concluding that internet access is down."))
    elif avg >= 150:
        findings.append(("warning", "High baseline latency. Possible causes include routing, ISP congestion, router load or a distant test host."))
    elif avg >= 80:
        findings.append(("info", "Elevated baseline latency. Compare another test host and repeat at a different time."))
    else:
        findings.append(("good", "Baseline latency is in a generally responsive range for this test target."))

    if loss is not None and loss >= 5:
        findings.append(("warning", f"Packet loss is {loss:.1f}%. This can cause voice/video interruptions and game lag."))
    elif loss is not None and loss > 0:
        findings.append(("info", f"Some packet loss ({loss:.1f}%) was measured. Repeat the test to check whether it persists."))
    if jitter is not None and jitter >= 20:
        findings.append(("warning", f"Latency variation (jitter) is high at {jitter:.1f} ms; real-time calls and games may be affected."))

    if signal is not None and signal < 50:
        findings.append(("warning", f"Wi-Fi signal is weak ({signal}%). Try moving closer to the access point or repositioning the repeater."))
    elif signal is not None:
        findings.append(("good", f"Reported Wi-Fi signal is {signal}%. Signal strength alone does not guarantee a clean radio channel."))

    if load and load.get("idle_ms") is not None and load.get("loaded_ms") is not None:
        delta = load["loaded_ms"] - load["idle_ms"]
        if delta >= 100:
            findings.append(("warning", f"Latency rose by {delta:.1f} ms under download load. This is consistent with bufferbloat or queueing under load; SQM/QoS on the router may help."))
        elif delta >= 30:
            findings.append(("info", f"Latency rose by {delta:.1f} ms under load. A moderate increase may be noticeable in real-time apps."))
        else:
            findings.append(("good", f"Latency increased by only {delta:.1f} ms in this load sample."))

    if speed and speed.get("download_mbps") is not None:
        findings.append(("info", f"Measured download throughput: {speed['download_mbps']:.1f} Mbps. Speed-test results vary with server, routing and current network use."))
    findings.append(("note", "These are indicators, not proof of a single root cause. Compare Wi-Fi with Ethernet and repeat tests to isolate the affected segment."))
    return findings


def get_advanced_wifi_info():
    """Best-effort radio details exposed by the local operating system."""
    info = {"band": None, "channel": None, "radio_type": None,
            "receive_mbps": None, "transmit_mbps": None}
    system = platform.system().lower()
    try:
        import subprocess
        if system == "windows":
            output = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=4, errors="replace"
            ).stdout
            import re
            patterns = {
                "radio_type": r"Radio type\\s*:\\s*(.+)",
                "channel": r"Channel\\s*:\\s*(\\d+)",
                "receive_mbps": r"Receive rate \\(Mbps\\)\\s*:\\s*(\\d+)",
                "transmit_mbps": r"Transmit rate \\(Mbps\\)\\s*:\\s*(\\d+)",
            }
            for key, pattern in patterns.items():
                match = re.search(pattern, output, re.I)
                if match:
                    info[key] = int(match.group(1)) if key != "radio_type" else match.group(1).strip()
            channel = info["channel"]
            if channel:
                info["band"] = "2.4 GHz" if channel <= 14 else ("5 GHz" if channel < 180 else "6 GHz (possible)")
        elif system == "linux":
            output = subprocess.run(
                ["nmcli", "-t", "-f", "ACTIVE,FREQ,CHAN,RATE", "dev", "wifi"],
                capture_output=True, text=True, timeout=4, errors="replace"
            ).stdout
            for line in output.splitlines():
                if line.startswith("yes:"):
                    parts = line.split(":")
                    if len(parts) >= 4:
                        try:
                            freq = int(parts[1])
                            info["band"] = "2.4 GHz" if freq < 3000 else ("5 GHz" if freq < 5925 else "6 GHz")
                            info["channel"] = int(parts[2])
                        except ValueError:
                            pass
                        info["receive_mbps"] = parts[3] or None
                    break
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    return info


def report_payload(ping, network, load=None, speed=None, history=None):
    return {
        "application": "Open Wifi",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "network": network,
        "ping": ping,
        "latency_under_load": load,
        "speed_test": speed,
        "recent_monitor_samples": history or [],
        "analysis": build_smart_analysis(ping or {}, network or {}, load, speed),
        "privacy_note": "Report contains local network name and diagnostic measurements. Review before sharing.",
    }
