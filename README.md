# Open Wifi

Open-source Wi-Fi diagnostics for **Windows, Linux and macOS**.

**Current version:** 0.1.0 — early prototype

Open Wifi measures basic connection latency and packet loss, reads Wi-Fi details exposed by the operating system, and turns the results into practical explanations.

## Download for Windows

A Windows standalone executable is built automatically by GitHub Actions. It is designed to run without a separate Python installation.

- Open the [Actions page](https://github.com/SimonWalther-Dev/Open-Wifi/actions).
- Select the latest successful **Build Windows executable** run.
- Download the `Open-Wifi-Windows` artifact.
- Extract the ZIP and start `OpenWifi.exe`.

Tagged versions (for example `v0.1.0`) are published as downloadable files on the [Releases page](https://github.com/SimonWalther-Dev/Open-Wifi/releases).

**Note:** The first build is still a prototype. Windows may show a SmartScreen warning because the executable is not code-signed. Only download builds from this official repository. A first launch can take a little longer because the one-file executable extracts its bundled files.

## Features

- Cross-platform desktop interface built with Python and PySide6.
- Switchable English and German interface.
- Dark and light themes.
- Ping latency and packet-loss check against a public test host (currently `1.1.1.1`).
- Best-effort Wi-Fi SSID and signal information from native OS tools.
- Rule-based explanations and recommendations.
- No account, telemetry, password collection, or scanning of other people's networks.

## Screenshots

Screenshots will be added after the first UI testing round.

## Requirements (when running from source)

- Python 3.10 or newer
- Windows 10/11, a recent Linux desktop, or macOS
- A working network connection
- Wi-Fi-specific details depend on OS tools and adapter support

## Run from source

```bash
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

On Windows, Open Wifi uses `netsh`. On Linux, it uses `nmcli` when available. On macOS, Wi-Fi detail detection is best-effort because Apple has deprecated the legacy Airport command on newer systems.

## How the diagnosis works

The first version sends a short series of ICMP echo requests to a public test host and calculates average latency and packet loss. It also reads signal information when the operating system exposes it.

**A high ping does not automatically mean weak Wi-Fi.** The cause may be local wireless interference, router load, internet congestion, routing, or the remote test host. ICMP can also be filtered. Recommendations are therefore presented as possible causes, not guaranteed diagnoses.

The app only inspects the computer's own active connection. It does not attempt to access routers, collect Wi-Fi passwords, or inspect other people's devices or networks.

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

- [x] Initial cross-platform desktop foundation
- [x] English and German UI
- [x] Dark and light themes
- [x] Basic latency and packet-loss measurement
- [x] Best-effort Wi-Fi information
- [x] Initial recommendations
- [x] Automated Windows executable build
- [ ] More reliable adapter detection on all platforms
- [ ] Optional download/upload speed test with explicit user consent
- [ ] Connection history and report export
- [ ] More comprehensive automated tests
- [ ] Packaged installers for Windows, Linux and macOS

## Contributing

Contributions are welcome! Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request. Please do not share passwords, private network credentials, or diagnostic logs containing personal information.


## AI Disclosing

I used AI to creat elements of the software 


## License

Open Wifi is released under the MIT License. See [LICENSE](LICENSE).
