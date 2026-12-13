# Open Wifi

Open-source connection diagnostics for **Windows, Linux and macOS**.

**Current version:** 0.1.0 — early prototype

Open Wifi measures latency, packet loss and latency variation, reads Wi-Fi details exposed by the operating system, and turns the results into practical explanations.

## Features

- Desktop dashboard with a compact navigation sidebar and modular metric cards.
- Dark and light appearance.
- Nine interface languages: English, German, Spanish, French, Italian, Dutch, Polish, Portuguese and Turkish.
- Automatically selects a supported language from the operating system on first launch.
- Editable ping destination: use an IP address or DNS hostname. Default: `8.8.8.8`.
- Average, minimum and maximum latency, packet loss and jitter.
- Better explanations for unreachable hosts, DNS errors, high latency, packet loss and unstable response times.
- Best-effort Wi-Fi SSID, signal, band, channel and radio-standard information from native OS tools.
- Optional live ping monitoring with a rolling local history and latency alerts.
- Optional capped download/upload speed test and latency-under-load measurement.
- Rule-based smart analysis that correlates latency, packet loss, jitter, Wi-Fi signal and load-test results.
- Exportable JSON diagnostic reports with a privacy reminder.
- No account, telemetry, password collection, or scanning of other people's networks.

## Download for Windows

A Windows standalone executable is built automatically by GitHub Actions. It is designed to run without a separate Python installation.

- Open the [Actions page](https://github.com/SimonWalther-Dev/Open-Wifi/actions).
- Select the latest successful **Build Windows executable** run.
- Download the `Open-Wifi-Windows` artifact.
- Extract the ZIP and start `OpenWifi.exe`.

Tagged versions are published on the [Releases page](https://github.com/SimonWalther-Dev/Open-Wifi/releases).

**Note:** The executable is not code-signed, so Windows SmartScreen may show a warning. Only download builds from this official repository.

## Requirements (when running from source)

- Python 3.10 or newer
- Windows 10/11, a recent Linux desktop, or macOS
- A working network connection

## Run from source

```bash
python -m venv .venv

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# Linux / macOS
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

On Windows, Open Wifi uses `netsh`. On Linux, it uses `nmcli` when available. On macOS, Wi-Fi detail detection is best-effort because Apple has deprecated the legacy Airport command on newer systems.

## How the diagnosis works

The app sends 12 ICMP echo requests to the selected host and calculates latency, packet loss and jitter from individual replies. The default target is Google's public DNS address `8.8.8.8`; users can enter another IP address or hostname. Some servers and networks filter ICMP, so a failed ping does not by itself prove that the internet connection is down.

**A high ping does not automatically mean weak Wi-Fi.** Possible causes include wireless interference, router load, internet congestion, routing, or the remote test host. Recommendations are therefore presented as likely areas to investigate, not guaranteed root-cause detection.

The optional speed test transfers up to approximately 9 MB per run using Cloudflare's public speed-test endpoint. Live monitoring sends periodic ping requests to the user-selected host. Reports may contain the local Wi-Fi network name; review the JSON file before sharing it. These optional features are started manually. The app only inspects the computer's own active connection. It does not attempt to access routers, collect Wi-Fi passwords, or inspect other people's devices or networks.

## Project structure

```text
Open-Wifi/
├── .github/workflows/build-windows.yml
├── open_wifi/
├── tests/
├── main.py
├── requirements.txt
├── pyproject.toml
├── LICENSE
└── README.md
```

## Roadmap

- [x] Cross-platform desktop foundation
- [x] Nine interface languages
- [x] Dark and light themes
- [x] Editable ping target
- [x] Latency, packet-loss and jitter measurements
- [x] Modular dashboard redesign
- [x] Automated Windows executable build
- [ ] More reliable adapter detection on all platforms
- [x] Optional download/upload speed test with explicit user consent
- [x] Local connection history and JSON report export
- [x] Live ping monitoring
- [x] Rule-based smart analysis and extended Wi-Fi radio details
- [ ] OS notifications and configurable background monitoring
- [ ] Signed installers and automatic update flow for Windows, Linux and macOS

## Contributing

Contributions are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Please do not share passwords, private network credentials, or diagnostic logs containing personal information.

## AI disclosure

AI was used to help develop parts of this software (for example translating).


## Donate

You can Donate to this project trough: 

https://www.paypal.me/SimonWaltherDev  

https://ko-fi.com/simonwaltherdev

(Both are Managed by Parents)

## License

Open Wifi is released under the MIT License. See [LICENSE](LICENSE).
