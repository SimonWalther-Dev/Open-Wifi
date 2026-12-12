import ipaddress
import platform
import re
import statistics
import subprocess


def validate_host(host):
    """Accept an IP address or a conventional DNS hostname."""
    host = (host or "").strip().rstrip(".")
    if not host or len(host) > 253 or any(ch.isspace() for ch in host):
        return False
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        pass
    if re.fullmatch(r"[A-Za-z0-9.-]+", host) is None:
        return False
    labels = host.split(".")
    return all(
        1 <= len(label) <= 63
        and re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?", label)
        for label in labels
    )


def ping_host(host="8.8.8.8", count=12):
    """Measure latency and loss using the native ping utility."""
    host = (host or "").strip()
    if not validate_host(host):
        return {
            "host": host, "avg_ms": None, "min_ms": None, "max_ms": None,
            "jitter_ms": None, "loss_percent": None, "received": 0,
            "sent": count, "status": "invalid_host",
        }

    is_windows = platform.system().lower() == "windows"
    command = (
        ["ping", "-n", str(count), "-w", "1500", host]
        if is_windows else ["ping", "-c", str(count), "-W", "2", host]
    )
    try:
        result = subprocess.run(
            command, capture_output=True, text=True,
            timeout=count * 2 + 8, errors="replace"
        )
        output = result.stdout + "\n" + result.stderr
    except FileNotFoundError:
        return {
            "host": host, "avg_ms": None, "min_ms": None, "max_ms": None,
            "jitter_ms": None, "loss_percent": None, "received": 0,
            "sent": count, "status": "ping_unavailable",
        }
    except subprocess.TimeoutExpired:
        return {
            "host": host, "avg_ms": None, "min_ms": None, "max_ms": None,
            "jitter_ms": None, "loss_percent": None, "received": 0,
            "sent": count, "status": "timeout",
        }
    except OSError:
        return {
            "host": host, "avg_ms": None, "min_ms": None, "max_ms": None,
            "jitter_ms": None, "loss_percent": None, "received": 0,
            "sent": count, "status": "error",
        }

    # Derive statistics from individual replies; summary text varies by OS language.
    times = [
        float(value.replace(",", "."))
        for value in re.findall(r"(?:time|zeit)[=<]\s*(\d+(?:[.,]\d+)?)\s*ms", output, re.I)
    ]
    received = len(times)
    loss = round((count - received) / count * 100, 1) if count else None
    average = round(statistics.mean(times), 2) if times else None
    jitter = (
        round(statistics.mean(abs(b - a) for a, b in zip(times, times[1:])), 2)
        if len(times) > 1 else None
    )

    status = "ok" if received else "no_reply"
    if not received and re.search(r"could not find host|unknown host|name or service not known|temporary failure in name resolution", output, re.I):
        status = "dns_error"

    return {
        "host": host, "avg_ms": average,
        "min_ms": min(times) if times else None,
        "max_ms": max(times) if times else None,
        "jitter_ms": jitter, "loss_percent": loss,
        "received": received, "sent": count, "status": status,
    }


def run_diagnosis(host="8.8.8.8"):
    return {"host": host, "ping": ping_host(host)}


def run_load_test(host="8.8.8.8"):
    """Compare idle ping with ping while downloading a capped 20 MB test payload."""
    import threading
    import time
    import urllib.request

    idle = ping_host(host, count=4)
    if idle.get("status") != "ok" or idle.get("avg_ms") is None:
        return {"idle_ms": None, "loaded_ms": None, "status": "idle_ping_failed"}

    samples = []
    stop = threading.Event()

    def ping_loop():
        while not stop.is_set():
            sample = ping_host(host, count=1)
            if sample.get("avg_ms") is not None:
                samples.append(sample["avg_ms"])
            stop.wait(0.35)

    def download_load():
        request = urllib.request.Request(
            "https://speed.cloudflare.com/__down?bytes=20000000",
            headers={"User-Agent": "OpenWifi/0.1"}
        )
        with urllib.request.urlopen(request, timeout=12) as response:
            remaining = 20 * 1024 * 1024
            while remaining > 0 and not stop.is_set():
                chunk = response.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)

    thread = threading.Thread(target=ping_loop, daemon=True)
    thread.start()
    download_error = None
    try:
        download_load()
    except Exception as exc:
        download_error = str(exc)
    finally:
        stop.set()
        thread.join(timeout=2)

    if download_error or not samples:
        return {"idle_ms": idle["avg_ms"], "loaded_ms": None, "status": "load_failed"}
    return {
        "idle_ms": idle["avg_ms"],
        "loaded_ms": round(statistics.mean(samples), 2),
        "status": "ok",
        "samples": len(samples),
    }
