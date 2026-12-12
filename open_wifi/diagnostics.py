import platform
import re
import subprocess


def ping_host(host="1.1.1.1", count=8):
    # Use the system ping command without extra dependencies.
    if platform.system().lower() == "windows":
        command = ["ping", "-n", str(count), "-w", "1500", host]
    else:
        command = ["ping", "-c", str(count), "-W", "2", host]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=22, errors="replace"
        )
        output = result.stdout + "\n" + result.stderr
    except (OSError, subprocess.TimeoutExpired):
        return {"avg_ms": None, "loss_percent": None, "received": 0, "sent": count}

    sent, received = count, 0
    if platform.system().lower() == "windows":
        match = re.search(
            r"Packets: Sent = (\d+), Received = (\d+), Lost = (\d+)",
            output, re.I
        )
    else:
        match = re.search(
            r"(\d+) packets transmitted, (\d+) (?:packets )?received", output
        )
    if match:
        sent, received = int(match.group(1)), int(match.group(2))

    average = None
    patterns = [
        r"Average = (\d+)ms",
        r"round-trip min/avg/max(?:/stddev)? = [\d.]+/([\d.]+)/",
        r"rtt min/avg/max(?:/mdev)? = [\d.]+/([\d.]+)/",
    ]
    for pattern in patterns:
        match = re.search(pattern, output, re.I)
        if match:
            average = float(match.group(1))
            break

    loss = round((sent - received) / sent * 100, 1) if sent else None
    return {"avg_ms": average, "loss_percent": loss, "received": received, "sent": sent}


def run_diagnosis(host="1.1.1.1"):
    return {"host": host, "ping": ping_host(host)}
