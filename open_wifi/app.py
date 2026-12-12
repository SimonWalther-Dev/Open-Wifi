from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QGridLayout, QTextEdit
)
from open_wifi.i18n import TEXT
from open_wifi.network_info import get_network_info
from open_wifi.diagnostics import run_diagnosis
from open_wifi.recommendations import build_recommendations


class DiagnosticWorker(QThread):
    result_ready = Signal(dict, dict)

    def run(self):
        # Keep network checks off the UI thread.
        self.result_ready.emit(get_network_info(), run_diagnosis())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang, self.theme = "en", "dark"
        self.network = get_network_info()
        self.setMinimumSize(760, 600)
        self.setup_ui()
        self.translate_ui()
        self.apply_theme()

    def setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(26, 22, 26, 22)
        layout.setSpacing(14)

        top = QHBoxLayout()
        self.heading = QLabel()
        self.heading.setObjectName("heading")
        top.addWidget(self.heading, 1)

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

        self.subtitle = QLabel()
        layout.addWidget(self.subtitle)

        metrics = QGridLayout()
        self.values = {}
        for index, key in enumerate(("latency", "loss", "signal")):
            card = QFrame()
            card.setObjectName("metricCard")
            card_layout = QVBoxLayout(card)
            label = QLabel()
            value = QLabel("—")
            value.setObjectName("metricValue")
            card_layout.addWidget(label)
            card_layout.addWidget(value)
            metrics.addWidget(card, 0, index)
            self.values[key] = (label, value)
        layout.addLayout(metrics)

        self.network_title = QLabel()
        self.network_title.setObjectName("sectionTitle")
        layout.addWidget(self.network_title)
        self.network_details = QLabel()
        self.network_details.setWordWrap(True)
        layout.addWidget(self.network_details)

        self.diagnosis_title = QLabel()
        self.diagnosis_title.setObjectName("sectionTitle")
        layout.addWidget(self.diagnosis_title)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output, 1)

        bottom = QHBoxLayout()
        self.footer = QLabel()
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
            f'{text["adapter"]}: {connection}    |    {text["ssid"]}: {ssid}'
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
            self.setStyleSheet(
                "QWidget{background:#171923;color:#edf0f7;font-size:13px}"
                "QLabel#heading{font-size:29px;font-weight:700}"
                "QLabel#sectionTitle{font-size:17px;font-weight:650;margin-top:6px}"
                "QFrame#metricCard{background:#222738;border:1px solid #343d52;border-radius:12px}"
                "QLabel#metricValue{font-size:24px;font-weight:700;color:#83b7ff}"
                "QTextEdit{background:#202637;border:1px solid #343d52;border-radius:10px;padding:10px}"
                "QComboBox{background:#252d40;padding:7px;border-radius:7px}"
                "QPushButton#primary{background:#3478e5;color:white;border:0;border-radius:8px;padding:12px 20px;font-weight:700}"
            )
        else:
            self.setStyleSheet(
                "QWidget{background:#f4f6fb;color:#202638;font-size:13px}"
                "QLabel#heading{font-size:29px;font-weight:700}"
                "QLabel#sectionTitle{font-size:17px;font-weight:650;margin-top:6px}"
                "QFrame#metricCard{background:white;border:1px solid #dce2ed;border-radius:12px}"
                "QLabel#metricValue{font-size:24px;font-weight:700;color:#2367c9}"
                "QTextEdit{background:white;border:1px solid #dce2ed;border-radius:10px;padding:10px}"
                "QComboBox{background:white;padding:7px;border:1px solid #dce2ed;border-radius:7px}"
                "QPushButton#primary{background:#2367c9;color:white;border:0;border-radius:8px;padding:12px 20px;font-weight:700}"
            )

    def start_scan(self):
        self.scan_button.setEnabled(False)
        self.output.setPlainText(TEXT[self.lang]["checking"])
        self.worker = DiagnosticWorker()
        self.worker.result_ready.connect(self.show_results)
        self.worker.start()

    def show_results(self, network, result):
        self.network = network
        text = TEXT[self.lang]
        ping = result["ping"]
        average, loss = ping["avg_ms"], ping["loss_percent"]
        self.values["latency"][1].setText(
            f"{average:.1f} {text['ms']}" if average is not None else "—"
        )
        self.values["loss"][1].setText(
            f"{loss:.1f}%" if loss is not None else "—"
        )
        self.show_network()
        lines = [
            text["done"], "", text["host_note"].format(host=result["host"]), ""
        ]
        lines.extend("• " + item for item in build_recommendations(ping, network, self.lang))
        lines.extend(["", text["again"]])
        self.output.setPlainText("\n".join(lines))
        self.scan_button.setEnabled(True)
