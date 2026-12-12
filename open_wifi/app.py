from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QGridLayout, QTextEdit,
    QLineEdit, QGroupBox
)
from open_wifi.i18n import TEXT
from open_wifi.network_info import get_network_info
from open_wifi.diagnostics import run_diagnosis, validate_host
from open_wifi.recommendations import build_recommendations


class DiagnosticWorker(QThread):
    result_ready = Signal(dict, dict)

    def __init__(self, host):
        super().__init__()
        self.host = host

    def run(self):
        # Keep network checks off the UI thread.
        self.result_ready.emit(get_network_info(), run_diagnosis(self.host))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang, self.theme = "en", "dark"
        self.network = get_network_info()
        self.setMinimumSize(900, 690)
        self.resize(1040, 780)
        self.setup_ui()
        self.translate_ui()
        self.apply_theme()

    def setup_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(18)

        top = QHBoxLayout()
        brand = QVBoxLayout()
        self.heading = QLabel()
        self.heading.setObjectName("heading")
        self.subtitle = QLabel()
        self.subtitle.setObjectName("muted")
        brand.addWidget(self.heading)
        brand.addWidget(self.subtitle)
        top.addLayout(brand, 1)

        self.status = QLabel("●")
        self.status.setObjectName("status")
        top.addWidget(self.status)
        self.lang_box = QComboBox()
        self.lang_box.addItem("English", "en")
        self.lang_box.addItem("Deutsch", "de")
        self.lang_box.currentIndexChanged.connect(self.change_language)
        top.addWidget(self.lang_box)
        self.theme_box = QComboBox()
        self.theme_box.addItem("Dark", "dark")
        self.theme_box.addItem("Light", "light")
        self.theme_box.currentIndexChanged.connect(self.change_theme)
        top.addWidget(self.theme_box)
        layout.addLayout(top)

        target_card = QFrame()
        target_card.setObjectName("panel")
        target_layout = QVBoxLayout(target_card)
        target_layout.setContentsMargins(18, 15, 18, 16)
        target_layout.setSpacing(8)
        self.target_label = QLabel()
        self.target_label.setObjectName("fieldLabel")
        target_layout.addWidget(self.target_label)
        target_row = QHBoxLayout()
        self.target_input = QLineEdit("8.8.8.8")
        self.target_input.setObjectName("targetInput")
        self.target_input.setClearButtonEnabled(True)
        target_row.addWidget(self.target_input, 1)
        self.target_hint = QLabel()
        self.target_hint.setObjectName("muted")
        target_row.addWidget(self.target_hint)
        target_layout.addLayout(target_row)
        self.target_note = QLabel()
        self.target_note.setObjectName("muted")
        target_layout.addWidget(self.target_note)
        layout.addWidget(target_card)

        metrics = QGridLayout()
        metrics.setSpacing(12)
        self.values = {}
        for index, key in enumerate(("latency", "loss", "jitter", "signal")):
            card = QFrame()
            card.setObjectName("metricCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 16, 18, 17)
            card_layout.setSpacing(9)
            label = QLabel()
            label.setObjectName("metricLabel")
            value = QLabel("—")
            value.setObjectName("metricValue")
            card_layout.addWidget(label)
            card_layout.addWidget(value)
            metrics.addWidget(card, 0, index)
            self.values[key] = (label, value)
        layout.addLayout(metrics)

        connection_card = QFrame()
        connection_card.setObjectName("panel")
        connection_layout = QVBoxLayout(connection_card)
        connection_layout.setContentsMargins(18, 15, 18, 16)
        self.network_title = QLabel()
        self.network_title.setObjectName("sectionTitle")
        connection_layout.addWidget(self.network_title)
        self.network_details = QLabel()
        self.network_details.setObjectName("muted")
        self.network_details.setWordWrap(True)
        connection_layout.addWidget(self.network_details)
        layout.addWidget(connection_card)

        analysis_card = QFrame()
        analysis_card.setObjectName("panel")
        analysis_layout = QVBoxLayout(analysis_card)
        analysis_layout.setContentsMargins(18, 15, 18, 14)
        analysis_layout.setSpacing(10)
        self.diagnosis_title = QLabel()
        self.diagnosis_title.setObjectName("sectionTitle")
        analysis_layout.addWidget(self.diagnosis_title)
        self.output = QTextEdit()
        self.output.setObjectName("results")
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(190)
        analysis_layout.addWidget(self.output, 1)
        layout.addWidget(analysis_card, 1)

        bottom = QHBoxLayout()
        self.footer = QLabel()
        self.footer.setObjectName("muted")
        self.footer.setWordWrap(True)
        bottom.addWidget(self.footer, 1)
        self.scan_button = QPushButton()
        self.scan_button.setObjectName("primary")
        self.scan_button.clicked.connect(self.start_scan)
        bottom.addWidget(self.scan_button)
        layout.addLayout(bottom)

    def translate_ui(self):
        text = TEXT[self.lang]
        self.setWindowTitle(text["title"])
        self.heading.setText(text["title"])
        self.subtitle.setText(text["subtitle"])
        self.target_label.setText(text["target"])
        self.target_input.setPlaceholderText(text["target_hint"])
        self.target_hint.setText(text["target_hint"])
        self.target_note.setText(text["target_note"])
        self.network_title.setText(text["network"])
        self.diagnosis_title.setText(text["diagnosis"])
        self.scan_button.setText(text["scan"])
        self.footer.setText(text["footer"])
        for key, (label, _) in self.values.items():
            label.setText(text[key])
        self.show_network()

    def show_network(self):
        text = TEXT[self.lang]
        ssid = self.network.get("ssid") or text["unknown"]
        connection = self.network.get("connection") or text["unknown"]
        self.network_details.setText(
            f'{text["adapter"]}: {connection}    •    {text["ssid"]}: {ssid}'
        )
        signal = self.network.get("signal_percent")
        dbm = self.network.get("signal_dbm")
        value = f"{signal}%" if signal is not None else (
            f"{dbm} {text['dbm']}" if dbm is not None else "—"
        )
        self.values["signal"][1].setText(value)

    def change_language(self):
        self.lang = self.lang_box.currentData()
        self.translate_ui()

    def change_theme(self):
        self.theme = self.theme_box.currentData()
        self.apply_theme()

    def apply_theme(self):
        if self.theme == "dark":
            bg, panel, border = "#111827", "#1b2638", "#2b3a50"
            fg, muted, accent, field = "#edf3fb", "#9aaac0", "#72a9ff", "#121d2d"
        else:
            bg, panel, border = "#f3f6fb", "#ffffff", "#dce4ef"
            fg, muted, accent, field = "#172338", "#64748b", "#2367c9", "#f7f9fc"
        self.setStyleSheet(f"""
            QWidget#root {{ background:{bg}; color:{fg}; font-size:13px; }}
            QLabel#heading {{ font-size:30px; font-weight:750; letter-spacing:0.3px; }}
            QLabel#muted {{ color:{muted}; }}
            QLabel#status {{ color:#36bd82; font-size:17px; padding:0 8px; }}
            QLabel#fieldLabel, QLabel#sectionTitle {{ font-size:15px; font-weight:650; }}
            QLabel#metricLabel {{ color:{muted}; font-size:12px; font-weight:600; }}
            QLabel#metricValue {{ color:{accent}; font-size:25px; font-weight:750; }}
            QFrame#panel, QFrame#metricCard {{
                background:{panel}; border:1px solid {border}; border-radius:12px;
            }}
            QLineEdit#targetInput {{
                background:{field}; color:{fg}; border:1px solid {border};
                border-radius:8px; padding:10px 12px; font-size:14px;
                selection-background-color:{accent};
            }}
            QComboBox {{
                background:{panel}; color:{fg}; border:1px solid {border};
                border-radius:7px; padding:7px 10px; min-width:78px;
            }}
            QComboBox QAbstractItemView {{
                background:{panel}; color:{fg}; selection-background-color:{accent};
            }}
            QTextEdit#results {{
                background:{field}; color:{fg}; border:1px solid {border};
                border-radius:8px; padding:10px; selection-background-color:{accent};
            }}
            QPushButton#primary {{
                background:{accent}; color:white; border:0; border-radius:8px;
                padding:12px 22px; font-weight:700; min-width:145px;
            }}
            QPushButton#primary:hover {{ background:#4d8fe9; }}
            QPushButton#primary:disabled {{ background:{muted}; color:{panel}; }}
        """)

    def start_scan(self):
        host = self.target_input.text().strip()
        if not validate_host(host):
            self.output.setPlainText(TEXT[self.lang]["invalid_host"])
            self.target_input.setFocus()
            return
        self.scan_button.setEnabled(False)
        self.status.setText("●")
        self.output.setPlainText(TEXT[self.lang]["checking"])
        self.worker = DiagnosticWorker(host)
        self.worker.result_ready.connect(self.show_results)
        self.worker.finished.connect(lambda: self.scan_button.setEnabled(True))
        self.worker.start()

    def show_results(self, network, result):
        self.network = network
        text = TEXT[self.lang]
        ping = result["ping"]
        for key, field in (
            ("latency", "avg_ms"), ("jitter", "jitter_ms"),
            ("loss", "loss_percent")
        ):
            value = ping.get(field)
            suffix = "%" if key == "loss" else f" {text['ms']}"
            self.values[key][1].setText(
                f"{value:.1f}{suffix}" if value is not None else "—"
            )
        self.show_network()
        if ping.get("status") == "ok":
            self.status.setText("●")
            self.status.setStyleSheet("color:#36bd82;font-size:17px")
        else:
            self.status.setText("●")
            self.status.setStyleSheet("color:#e6a23c;font-size:17px")
        lines = [
            text["done"],
            text["host_note"].format(
                host=result["host"], received=ping["received"], sent=ping["sent"]
            ),
        ]
        if ping.get("min_ms") is not None:
            lines.append(
                f'{text["min"]}: {ping["min_ms"]:.1f} ms    '
                f'{text["max"]}: {ping["max_ms"]:.1f} ms'
            )
        lines.extend(["", *("• " + item for item in build_recommendations(ping, network, self.lang)), "", text["again"]])
        self.output.setPlainText("\n".join(lines))
