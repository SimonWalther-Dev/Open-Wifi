from PySide6.QtCore import QThread, Signal, QSettings, QLocale, Qt, QPropertyAnimation, QEasingCurve, QSequentialAnimationGroup
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QGraphicsDropShadowEffect, QGraphicsOpacityEffect,
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QGridLayout, QTextEdit,
    QLineEdit, QStackedWidget
)

from open_wifi.i18n import TEXT
from open_wifi.network_info import get_network_info
from open_wifi.diagnostics import run_diagnosis, validate_host
from open_wifi.recommendations import build_recommendations


LANGUAGES = [
    ("English", "en"), ("Deutsch", "de"), ("Español", "es"),
    ("Français", "fr"), ("Italiano", "it"), ("Nederlands", "nl"),
    ("Polski", "pl"), ("Português", "pt"), ("Türkçe", "tr"),
]


class AnimatedCard(QFrame):
    """Card with a restrained shadow animation on hover."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMouseTracking(True)
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setBlurRadius(4)
        self.shadow.setOffset(0, 1)
        self.shadow.setColor(QColor(0, 0, 0, 38))
        self.setGraphicsEffect(self.shadow)
        self._shadow_animation = None

    def _animate_shadow(self, target):
        if self._shadow_animation is not None:
            self._shadow_animation.stop()
        animation = QPropertyAnimation(self.shadow, b"blurRadius", self)
        animation.setDuration(190)
        animation.setStartValue(self.shadow.blurRadius())
        animation.setEndValue(target)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        self._shadow_animation = animation
        animation.start()

    def enterEvent(self, event):
        self._animate_shadow(13)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._animate_shadow(4)
        super().leaveEvent(event)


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
        self.settings = QSettings("OpenWifi", "OpenWifi")
        system_language = QLocale.system().name().split("_")[0].lower()
        default_language = system_language if system_language in TEXT else "en"
        self.lang = self.settings.value("language", default_language)
        if self.lang not in TEXT:
            self.lang = default_language
        self.theme = self.settings.value("theme", "dark")
        if self.theme not in ("dark", "light"):
            self.theme = "dark"
        self.network = get_network_info()
        self.last_ping = None
        self.setMinimumSize(980, 690)
        self.resize(1180, 820)
        self.setup_ui()
        self.translate_ui()
        self.apply_theme()
        self.set_page(0)

    def setup_ui(self):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        shell = QHBoxLayout(root)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(190)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(16, 20, 16, 16)
        side_layout.setSpacing(10)

        brand = QHBoxLayout()
        logo = QLabel("◈")
        logo.setObjectName("brandMark")
        logo.setFixedSize(38, 38)
        logo.setAlignment(Qt.AlignCenter)
        brand.addWidget(logo)
        brand_name = QLabel("Open Wifi")
        brand_name.setObjectName("brandName")
        brand.addWidget(brand_name)
        brand.addStretch(1)
        side_layout.addLayout(brand)
        side_layout.addSpacing(26)

        self.overview_nav = QPushButton("▦   Overview")
        self.overview_nav.setObjectName("navButton")
        self.overview_nav.setCheckable(True)
        self.overview_nav.clicked.connect(lambda: self.set_page(0))
        side_layout.addWidget(self.overview_nav)

        self.settings_nav = QPushButton("⚙   Settings")
        self.settings_nav.setObjectName("navButton")
        self.settings_nav.setCheckable(True)
        self.settings_nav.clicked.connect(lambda: self.set_page(1))
        side_layout.addWidget(self.settings_nav)
        side_layout.addStretch(1)

        version = QLabel("OPEN SOURCE\nNETWORK TOOLS")
        version.setObjectName("sideFoot")
        side_layout.addWidget(version)
        shell.addWidget(sidebar)

        content = QWidget()
        content.setObjectName("content")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(28, 22, 28, 22)
        content_layout.setSpacing(16)

        topbar = QHBoxLayout()
        self.page_heading = QLabel()
        self.page_heading.setObjectName("pageHeading")
        topbar.addWidget(self.page_heading, 1)
        self.status_dot = QLabel("●")
        self.status_dot.setObjectName("statusDot")
        self.status_effect = QGraphicsOpacityEffect(self.status_dot)
        self.status_effect.setOpacity(1.0)
        self.status_dot.setGraphicsEffect(self.status_effect)
        self.scan_pulse = QSequentialAnimationGroup(self)
        for start, end in ((1.0, 0.35), (0.35, 1.0)):
            pulse = QPropertyAnimation(self.status_effect, b"opacity")
            pulse.setDuration(620)
            pulse.setStartValue(start)
            pulse.setEndValue(end)
            pulse.setEasingCurve(QEasingCurve.InOutSine)
            self.scan_pulse.addAnimation(pulse)
        self.scan_pulse.setLoopCount(-1)
        topbar.addWidget(self.status_dot)
        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        topbar.addWidget(self.status_label)
        content_layout.addLayout(topbar)

        self.pages = QStackedWidget()
        self.pages.setObjectName("pages")
        self.pages.addWidget(self.build_overview_page())
        self.pages.addWidget(self.build_settings_page())
        self.pages_effect = QGraphicsOpacityEffect(self.pages)
        self.pages_effect.setOpacity(1.0)
        self.pages.setGraphicsEffect(self.pages_effect)
        self.page_transition = None
        content_layout.addWidget(self.pages, 1)

        self.footer = QLabel()
        self.footer.setObjectName("footer")
        content_layout.addWidget(self.footer)
        shell.addWidget(content, 1)

    def build_overview_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        self.overview_subtitle = QLabel()
        self.overview_subtitle.setObjectName("muted")
        layout.addWidget(self.overview_subtitle)

        target_card = AnimatedCard()
        target_card.setObjectName("panel")
        target_layout = QVBoxLayout(target_card)
        target_layout.setContentsMargins(16, 14, 16, 14)
        target_layout.setSpacing(8)
        self.target_label = QLabel()
        self.target_label.setObjectName("fieldLabel")
        target_layout.addWidget(self.target_label)

        target_row = QHBoxLayout()
        self.target_input = QLineEdit(self.settings.value("host", "8.8.8.8"))
        self.target_input.setObjectName("targetInput")
        self.target_input.setClearButtonEnabled(True)
        self.target_input.returnPressed.connect(self.start_scan)
        target_row.addWidget(self.target_input, 1)
        self.scan_button = QPushButton()
        self.scan_button.setObjectName("primary")
        self.scan_button.clicked.connect(self.start_scan)
        target_row.addWidget(self.scan_button)
        target_layout.addLayout(target_row)

        self.target_note = QLabel()
        self.target_note.setObjectName("muted")
        target_layout.addWidget(self.target_note)
        layout.addWidget(target_card)

        metrics = QGridLayout()
        metrics.setSpacing(12)
        self.values = {}
        for index, key in enumerate(("latency", "loss", "jitter", "signal")):
            card = AnimatedCard()
            card.setObjectName("metricCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 14, 16, 15)
            card_layout.setSpacing(8)
            accent = QFrame()
            accent.setObjectName("metricAccent")
            accent.setFixedHeight(3)
            card_layout.addWidget(accent)
            label = QLabel()
            label.setObjectName("metricLabel")
            value = QLabel("—")
            value.setObjectName("metricValue")
            card_layout.addWidget(label)
            card_layout.addWidget(value)
            metrics.addWidget(card, 0, index)
            self.values[key] = (label, value)
        layout.addLayout(metrics)

        lower = QHBoxLayout()
        lower.setSpacing(12)

        connection_card = AnimatedCard()
        connection_card.setObjectName("panel")
        connection_layout = QVBoxLayout(connection_card)
        connection_layout.setContentsMargins(16, 15, 16, 16)
        connection_layout.setSpacing(12)
        self.connection_title = QLabel()
        self.connection_title.setObjectName("sectionTitle")
        connection_layout.addWidget(self.connection_title)
        self.network_details = QLabel()
        self.network_details.setObjectName("networkDetails")
        self.network_details.setWordWrap(True)
        connection_layout.addWidget(self.network_details)
        connection_layout.addStretch(1)
        lower.addWidget(connection_card, 1)

        analysis_card = AnimatedCard()
        analysis_card.setObjectName("panel")
        analysis_layout = QVBoxLayout(analysis_card)
        analysis_layout.setContentsMargins(16, 15, 16, 14)
        analysis_layout.setSpacing(10)
        self.diagnosis_title = QLabel()
        self.diagnosis_title.setObjectName("sectionTitle")
        analysis_layout.addWidget(self.diagnosis_title)
        self.output = QTextEdit()
        self.output.setObjectName("results")
        self.output.setReadOnly(True)
        self.output.setMinimumHeight(190)
        analysis_layout.addWidget(self.output, 1)
        lower.addWidget(analysis_card, 2)
        layout.addLayout(lower, 1)
        return page

    def build_settings_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        self.settings_subtitle = QLabel()
        self.settings_subtitle.setObjectName("muted")
        layout.addWidget(self.settings_subtitle)

        settings_row = QHBoxLayout()
        settings_row.setSpacing(12)

        language_card = AnimatedCard()
        language_card.setObjectName("panel")
        language_layout = QVBoxLayout(language_card)
        language_layout.setContentsMargins(18, 18, 18, 18)
        language_layout.setSpacing(12)
        self.language_label = QLabel()
        self.language_label.setObjectName("fieldLabel")
        language_layout.addWidget(self.language_label)
        self.language_box = QComboBox()
        for label, code in LANGUAGES:
            self.language_box.addItem(label, code)
        self.language_box.currentIndexChanged.connect(self.change_language)
        language_layout.addWidget(self.language_box)
        language_layout.addStretch(1)
        settings_row.addWidget(language_card, 1)

        theme_card = AnimatedCard()
        theme_card.setObjectName("panel")
        theme_layout = QVBoxLayout(theme_card)
        theme_layout.setContentsMargins(18, 18, 18, 18)
        theme_layout.setSpacing(12)
        self.theme_label = QLabel()
        self.theme_label.setObjectName("fieldLabel")
        theme_layout.addWidget(self.theme_label)
        self.theme_box = QComboBox()
        self.theme_box.currentIndexChanged.connect(self.change_theme)
        theme_layout.addWidget(self.theme_box)
        theme_layout.addStretch(1)
        settings_row.addWidget(theme_card, 1)
        layout.addLayout(settings_row)

        info_card = AnimatedCard()
        info_card.setObjectName("panel")
        info_layout = QVBoxLayout(info_card)
        info_layout.setContentsMargins(18, 18, 18, 18)
        info_layout.setSpacing(8)
        self.about_title = QLabel()
        self.about_title.setObjectName("sectionTitle")
        info_layout.addWidget(self.about_title)
        self.about_text = QLabel()
        self.about_text.setObjectName("muted")
        self.about_text.setWordWrap(True)
        info_layout.addWidget(self.about_text)
        layout.addWidget(info_card)
        layout.addStretch(1)

        self.settings_note = QLabel()
        self.settings_note.setObjectName("muted")
        layout.addWidget(self.settings_note)
        return page

    def translate_ui(self):
        text = TEXT[self.lang]
        self.setWindowTitle(text["title"])
        self.overview_nav.setText("▦   " + text["nav_overview"])
        self.settings_nav.setText("⚙   " + text["nav_settings"])
        self.footer.setText(text["footer"])
        self.overview_subtitle.setText(text["overview_subtitle"])
        self.target_label.setText(text["target"])
        self.target_input.setPlaceholderText(text["target_hint"])
        self.target_note.setText(text["target_note"])
        self.scan_button.setText(text["scan"])
        self.connection_title.setText(text["network"])
        self.diagnosis_title.setText(text["diagnosis"])
        self.settings_subtitle.setText(text["settings_subtitle"])
        self.language_label.setText(text["language"])
        self.theme_label.setText(text["theme"])
        self.about_title.setText(text["about_title"])
        self.about_text.setText(text["about_text"])
        self.settings_note.setText(text["settings_note"])
        for key, (label, _) in self.values.items():
            label.setText(text[key])

        selected_lang = self.language_box.findData(self.lang)
        if selected_lang >= 0:
            self.language_box.blockSignals(True)
            self.language_box.setCurrentIndex(selected_lang)
            self.language_box.blockSignals(False)

        self.theme_box.blockSignals(True)
        self.theme_box.clear()
        self.theme_box.addItem(text["dark"], "dark")
        self.theme_box.addItem(text["light"], "light")
        self.theme_box.setCurrentIndex(0 if self.theme == "dark" else 1)
        self.theme_box.blockSignals(False)

        self.page_heading.setText(
            text["overview_title"] if self.pages.currentIndex() == 0 else text["settings_title"]
        )
        self.status_label.setText(text["ready"])
        self.show_network()
        if self.last_ping is not None:
            self.render_results(self.last_ping)

    def show_network(self):
        text = TEXT[self.lang]
        ssid = self.network.get("ssid") or text["unknown"]
        connection = self.network.get("connection") or text["unknown"]
        details = f'{text["adapter"]}:  {connection}\n{text["ssid"]}:  {ssid}'
        signal = self.network.get("signal_percent")
        dbm = self.network.get("signal_dbm")
        if signal is not None:
            details += f'\n{text["signal"]}:  {signal}%'
        elif dbm is not None:
            details += f'\n{text["signal"]}:  {dbm} {text["dbm"]}'
        self.network_details.setText(details)
        value = f"{signal}%" if signal is not None else (
            f"{dbm} {text['dbm']}" if dbm is not None else "—"
        )
        self.values["signal"][1].setText(value)

    def set_page(self, index):
        self.pages.setCurrentIndex(index)
        self.overview_nav.setChecked(index == 0)
        self.settings_nav.setChecked(index == 1)
        text = TEXT[self.lang]
        self.page_heading.setText(
            text["overview_title"] if index == 0 else text["settings_title"]
        )

        # Fade the newly selected page in without delaying interaction.
        if self.page_transition is not None:
            self.page_transition.stop()
        self.pages_effect.setOpacity(0.72)
        self.page_transition = QPropertyAnimation(
            self.pages_effect, b"opacity", self
        )
        self.page_transition.setDuration(240)
        self.page_transition.setStartValue(0.72)
        self.page_transition.setEndValue(1.0)
        self.page_transition.setEasingCurve(QEasingCurve.OutCubic)
        self.page_transition.start()

    def change_language(self):
        self.lang = self.language_box.currentData()
        self.settings.setValue("language", self.lang)
        self.translate_ui()

    def change_theme(self):
        self.theme = self.theme_box.currentData()
        self.settings.setValue("theme", self.theme)
        self.apply_theme()

    def apply_theme(self):
        if self.theme == "dark":
            bg, sidebar, panel, border = "#171b22", "#12161c", "#202630", "#303a47"
            fg, muted, accent, field = "#edf2f7", "#99a6b5", "#51c7b1", "#171d25"
        else:
            bg, sidebar, panel, border = "#f0f3f6", "#e7ecf0", "#ffffff", "#d9e0e7"
            fg, muted, accent, field = "#1b2733", "#657584", "#168b79", "#f7f9fb"

        self.setStyleSheet(f"""
            QWidget#root, QWidget#content {{ background:{bg}; color:{fg}; font-size:13px; }}
            QFrame#sidebar {{ background:{sidebar}; border-right:1px solid {border}; }}
            QLabel#brandMark {{
                background:{accent}; color:#10201f; border-radius:10px;
                font-size:22px; font-weight:800;
            }}
            QLabel#brandName {{ font-size:16px; font-weight:750; }}
            QLabel#sideFoot {{ color:{muted}; font-size:10px; font-weight:650; letter-spacing:1px; }}
            QLabel#pageHeading {{ font-size:22px; font-weight:750; }}
            QLabel#muted, QLabel#footer {{ color:{muted}; }}
            QLabel#footer {{ font-size:11px; }}
            QLabel#statusDot {{ color:{accent}; font-size:15px; }}
            QLabel#statusLabel {{ color:{muted}; font-size:12px; }}
            QLabel#fieldLabel, QLabel#sectionTitle {{ font-size:14px; font-weight:700; }}
            QLabel#metricLabel {{ color:{muted}; font-size:11px; font-weight:650; }}
            QLabel#metricValue {{ color:{fg}; font-size:25px; font-weight:750; }}
            QFrame#panel, QFrame#metricCard {{
                background:{panel}; border:1px solid {border}; border-radius:10px;
            }}
            QFrame#metricAccent {{ background:{accent}; border:0; border-radius:1px; }}
            QPushButton#navButton {{
                text-align:left; color:{muted}; background:transparent; border:0;
                border-left:3px solid transparent; border-radius:6px;
                padding:11px 10px; font-weight:650;
            }}
            QPushButton#navButton:hover {{ background:{panel}; color:{fg}; }}
            QPushButton#navButton:checked {{
                background:{panel}; color:{fg}; border-left:3px solid {accent};
            }}
            QLineEdit#targetInput, QTextEdit#results, QComboBox {{
                background:{field}; color:{fg}; border:1px solid {border};
                border-radius:7px; padding:9px 10px;
                selection-background-color:{accent};
            }}
            QLineEdit#targetInput {{ font-size:14px; }}
            QTextEdit#results {{ padding:10px; }}
            QComboBox {{ min-width:140px; }}
            QComboBox QAbstractItemView {{
                background:{panel}; color:{fg}; selection-background-color:{accent};
                border:1px solid {border};
            }}
            QPushButton#primary {{
                background:{accent}; color:#10201f; border:0; border-radius:7px;
                padding:11px 20px; font-weight:750; min-width:145px;
            }}
            QPushButton#primary:hover {{ background:#70d9c6; }}
            QPushButton#primary:disabled {{ background:{muted}; color:{panel}; }}
        """)

    def start_scan(self):
        host = self.target_input.text().strip()
        if not validate_host(host):
            self.output.setPlainText(TEXT[self.lang]["invalid_host"])
            self.target_input.setFocus()
            return
        self.settings.setValue("host", host)
        self.scan_button.setEnabled(False)
        self.status_label.setText(TEXT[self.lang]["checking"])
        self.status_dot.setStyleSheet("color:#51c7b1;font-size:15px")
        self.status_effect.setOpacity(1.0)
        self.scan_pulse.start()
        self.output.setPlainText(TEXT[self.lang]["checking"])
        self.worker = DiagnosticWorker(host)
        self.worker.result_ready.connect(self.show_results)
        self.worker.finished.connect(lambda: self.scan_button.setEnabled(True))
        self.worker.start()

    def show_results(self, network, result):
        self.scan_pulse.stop()
        self.status_effect.setOpacity(1.0)
        self.network = network
        self.last_ping = result["ping"]
        self.render_results(self.last_ping)
        self.show_network()
        if self.last_ping.get("status") == "ok":
            self.status_label.setText(TEXT[self.lang]["done"])
            self.status_dot.setStyleSheet("color:#51c7b1;font-size:15px")
        else:
            self.status_label.setText(TEXT[self.lang]["no_reply"])
            self.status_dot.setStyleSheet("color:#d99a43;font-size:15px")

    def render_results(self, ping):
        text = TEXT[self.lang]
        for key, field in (
            ("latency", "avg_ms"), ("jitter", "jitter_ms"),
            ("loss", "loss_percent")
        ):
            value = ping.get(field)
            suffix = "%" if key == "loss" else f" {text['ms']}"
            self.values[key][1].setText(
                f"{value:.1f}{suffix}" if value is not None else "—"
            )

        lines = [
            text["done"],
            text["host_note"].format(
                host=ping.get("host", ""), received=ping.get("received", 0),
                sent=ping.get("sent", 0)
            ),
        ]
        if ping.get("min_ms") is not None:
            lines.append(
                f'{text["min"]}: {ping["min_ms"]:.1f} ms    '
                f'{text["max"]}: {ping["max_ms"]:.1f} ms'
            )
        lines.extend([
            "",
            *("• " + item for item in build_recommendations(ping, self.network, self.lang)),
            "",
            text["again"],
        ])
        self.output.setPlainText("\n".join(lines))
