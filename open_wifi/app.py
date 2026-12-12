from PySide6.QtCore import QThread, Signal, QSettings, QLocale, Qt, QUrl, QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QComboBox, QFrame, QGridLayout, QTextEdit,
    QLineEdit, QStackedWidget, QDialog, QFileDialog, QScrollArea
)

from open_wifi.i18n import TEXT
from open_wifi.network_info import get_network_info
from open_wifi.diagnostics import run_diagnosis, validate_host
from open_wifi.recommendations import build_recommendations
from open_wifi.advanced_diagnostics import run_speed_test, build_smart_analysis, get_advanced_wifi_info, report_payload


LANGUAGES = [
    ("English", "en"), ("Deutsch", "de"), ("Español", "es"),
    ("Français", "fr"), ("Italiano", "it"), ("Nederlands", "nl"),
    ("Polski", "pl"), ("Português", "pt"), ("Türkçe", "tr"),
]



DONATE_TEXT = {
    "en": {
        "nav": "Donate",
        "page_title": "Support Open Wifi",
        "subtitle": "Open Wifi is a free, open-source project. Your support helps make continued development possible.",
        "card_title": "Why donations matter",
        "card_text": "Donations help support the time and effort needed to maintain Open Wifi, improve its diagnostics, fix bugs and add new features. The project can remain free and open source for everyone.",
        "thanks": "Thank you for using Open Wifi and considering supporting its development.",
        "button": "Donate",
        "dialog_title": "Before you continue",
        "dialog_intro": "Thank you for considering a donation to Open Wifi!",
        "disclaimer_title": "Please read before donating",
        "disclaimer_1": "Donations are voluntary. They are not a purchase or payment for a product or service.",
        "disclaimer_2": "A donation does not guarantee specific features, personal support or a particular development schedule.",
        "disclaimer_3": "Payments are processed by PayPal. The PayPal account and payment management are managed by my parents.",
        "disclaimer_4": "You will leave Open Wifi and open PayPal in your browser. Review PayPal's information before confirming. Open Wifi does not collect payment details.",
        "cancel": "Cancel",
        "continue": "Donate with PayPal"
    },
    "de": {
        "nav": "Donate",
        "page_title": "Open Wifi unterstützen",
        "subtitle": "Open Wifi ist ein kostenloses Open-Source-Projekt. Deine Unterstützung hilft dabei, die Weiterentwicklung möglich zu machen.",
        "card_title": "Warum Spenden helfen",
        "card_text": "Spenden unterstützen den Zeit- und Arbeitsaufwand für die Pflege von Open Wifi, bessere Diagnosen, Fehlerbehebungen und neue Funktionen. Das Projekt kann dadurch für alle kostenlos und quelloffen bleiben.",
        "thanks": "Danke, dass du Open Wifi verwendest und eine Unterstützung des Projekts in Betracht ziehst.",
        "button": "Spenden",
        "dialog_title": "Bevor es weitergeht",
        "dialog_intro": "Vielen Dank, dass du eine Spende für Open Wifi in Betracht ziehst!",
        "disclaimer_title": "Bitte vor dem Spenden lesen",
        "disclaimer_1": "Spenden sind freiwillig. Sie sind kein Kauf und keine Zahlung für ein Produkt oder eine Dienstleistung.",
        "disclaimer_2": "Eine Spende garantiert keine bestimmten Funktionen, persönlichen Support oder einen festen Entwicklungszeitplan.",
        "disclaimer_3": "Die Zahlung wird über PayPal abgewickelt. Das PayPal-Konto und die Zahlungsverwaltung werden von meinen Eltern verwaltet.",
        "disclaimer_4": "Du verlässt Open Wifi und öffnest PayPal im Browser. Prüfe dort alle Angaben vor dem Bestätigen. Open Wifi erfasst keine Zahlungsdaten.",
        "cancel": "Abbrechen",
        "continue": "Mit PayPal spenden"
    },
    "es": {
        "nav": "Donar",
        "page_title": "Apoya Open Wifi",
        "subtitle": "Open Wifi es un proyecto gratuito y de código abierto. Tu apoyo ayuda a que pueda seguir desarrollándose.",
        "card_title": "Por qué ayudan las donaciones",
        "card_text": "Las donaciones ayudan a cubrir el tiempo y el esfuerzo necesarios para mantener Open Wifi, mejorar sus diagnósticos, corregir errores y añadir funciones. Así, el proyecto puede seguir siendo gratuito y de código abierto para todos.",
        "thanks": "Gracias por usar Open Wifi y por considerar apoyar su desarrollo.",
        "button": "Donar",
        "dialog_title": "Antes de continuar",
        "dialog_intro": "¡Gracias por considerar una donación a Open Wifi!",
        "disclaimer_title": "Lee esto antes de donar",
        "disclaimer_1": "Las donaciones son voluntarias. No constituyen una compra ni el pago de un producto o servicio.",
        "disclaimer_2": "Una donación no garantiza funciones concretas, asistencia personal ni un calendario de desarrollo específico.",
        "disclaimer_3": "Los pagos se procesan mediante PayPal. Mis padres gestionan la cuenta de PayPal y los pagos.",
        "disclaimer_4": "Saldrás de Open Wifi y PayPal se abrirá en tu navegador. Revisa la información de PayPal antes de confirmar. Open Wifi no recopila datos de pago.",
        "cancel": "Cancelar",
        "continue": "Donar con PayPal"
    },
    "fr": {
        "nav": "Faire un don",
        "page_title": "Soutenir Open Wifi",
        "subtitle": "Open Wifi est un projet gratuit et open source. Votre soutien contribue à rendre son développement continu possible.",
        "card_title": "Pourquoi les dons sont utiles",
        "card_text": "Les dons contribuent au temps et au travail nécessaires pour maintenir Open Wifi, améliorer les diagnostics, corriger les erreurs et ajouter des fonctionnalités. Le projet peut ainsi rester gratuit et open source pour tous.",
        "thanks": "Merci d’utiliser Open Wifi et d’envisager de soutenir son développement.",
        "button": "Faire un don",
        "dialog_title": "Avant de continuer",
        "dialog_intro": "Merci d’envisager un don à Open Wifi !",
        "disclaimer_title": "À lire avant de faire un don",
        "disclaimer_1": "Les dons sont volontaires. Il ne s’agit ni d’un achat ni du paiement d’un produit ou d’un service.",
        "disclaimer_2": "Un don ne garantit aucune fonctionnalité précise, assistance personnelle ou date de développement.",
        "disclaimer_3": "Les paiements sont traités par PayPal. Le compte PayPal et la gestion des paiements sont administrés par mes parents.",
        "disclaimer_4": "Vous quitterez Open Wifi et PayPal s’ouvrira dans votre navigateur. Vérifiez les informations de PayPal avant de confirmer. Open Wifi ne collecte aucune donnée de paiement.",
        "cancel": "Annuler",
        "continue": "Faire un don avec PayPal"
    },
    "it": {
        "nav": "Dona",
        "page_title": "Sostieni Open Wifi",
        "subtitle": "Open Wifi è un progetto gratuito e open source. Il tuo sostegno aiuta a renderne possibile lo sviluppo continuo.",
        "card_title": "Perché le donazioni sono importanti",
        "card_text": "Le donazioni aiutano a sostenere il tempo e il lavoro necessari per mantenere Open Wifi, migliorare la diagnostica, correggere i problemi e aggiungere nuove funzionalità. Il progetto può così restare gratuito e open source per tutti.",
        "thanks": "Grazie per usare Open Wifi e per considerare di sostenerne lo sviluppo.",
        "button": "Dona",
        "dialog_title": "Prima di continuare",
        "dialog_intro": "Grazie per aver preso in considerazione una donazione a Open Wifi!",
        "disclaimer_title": "Leggi prima di donare",
        "disclaimer_1": "Le donazioni sono volontarie. Non sono un acquisto né il pagamento di un prodotto o servizio.",
        "disclaimer_2": "Una donazione non garantisce funzioni specifiche, assistenza personale o tempi di sviluppo precisi.",
        "disclaimer_3": "I pagamenti sono elaborati da PayPal. Il conto PayPal e la gestione dei pagamenti sono amministrati dai miei genitori.",
        "disclaimer_4": "Uscirai da Open Wifi e PayPal si aprirà nel browser. Controlla le informazioni di PayPal prima di confermare. Open Wifi non raccoglie dati di pagamento.",
        "cancel": "Annulla",
        "continue": "Dona con PayPal"
    },
    "nl": {
        "nav": "Doneren",
        "page_title": "Steun Open Wifi",
        "subtitle": "Open Wifi is een gratis opensourceproject. Jouw steun helpt om de verdere ontwikkeling mogelijk te maken.",
        "card_title": "Waarom donaties helpen",
        "card_text": "Donaties ondersteunen de tijd en het werk die nodig zijn om Open Wifi te onderhouden, de diagnose te verbeteren, fouten op te lossen en functies toe te voegen. Zo kan het project gratis en opensource blijven voor iedereen.",
        "thanks": "Bedankt voor het gebruiken van Open Wifi en het overwegen van steun voor de ontwikkeling.",
        "button": "Doneren",
        "dialog_title": "Voordat je verdergaat",
        "dialog_intro": "Bedankt dat je een donatie aan Open Wifi overweegt!",
        "disclaimer_title": "Lees dit voordat je doneert",
        "disclaimer_1": "Donaties zijn vrijwillig. Het is geen aankoop of betaling voor een product of dienst.",
        "disclaimer_2": "Een donatie garandeert geen specifieke functies, persoonlijke ondersteuning of vaste ontwikkelplanning.",
        "disclaimer_3": "Betalingen worden verwerkt via PayPal. Mijn ouders beheren het PayPal-account en de betalingen.",
        "disclaimer_4": "Je verlaat Open Wifi en PayPal wordt in je browser geopend. Controleer de informatie van PayPal voordat je bevestigt. Open Wifi verzamelt geen betaalgegevens.",
        "cancel": "Annuleren",
        "continue": "Doneren met PayPal"
    },
    "pl": {
        "nav": "Wesprzyj",
        "page_title": "Wesprzyj Open Wifi",
        "subtitle": "Open Wifi to darmowy projekt open source. Twoje wsparcie pomaga umożliwić jego dalszy rozwój.",
        "card_title": "Dlaczego darowizny pomagają",
        "card_text": "Darowizny wspierają czas i pracę potrzebne do utrzymania Open Wifi, ulepszania diagnostyki, naprawiania błędów i dodawania funkcji. Dzięki temu projekt może pozostać bezpłatny i otwarty dla wszystkich.",
        "thanks": "Dziękujemy za korzystanie z Open Wifi i rozważenie wsparcia jego rozwoju.",
        "button": "Wesprzyj",
        "dialog_title": "Zanim przejdziesz dalej",
        "dialog_intro": "Dziękujemy za rozważenie darowizny na rzecz Open Wifi!",
        "disclaimer_title": "Przeczytaj przed przekazaniem darowizny",
        "disclaimer_1": "Darowizny są dobrowolne. Nie są zakupem ani opłatą za produkt lub usługę.",
        "disclaimer_2": "Darowizna nie gwarantuje określonych funkcji, indywidualnego wsparcia ani konkretnego harmonogramu rozwoju.",
        "disclaimer_3": "Płatności są obsługiwane przez PayPal. Moi rodzice zarządzają kontem PayPal i płatnościami.",
        "disclaimer_4": "Otworzysz PayPal w przeglądarce poza Open Wifi. Przed potwierdzeniem sprawdź informacje w PayPal. Open Wifi nie zbiera danych płatniczych.",
        "cancel": "Anuluj",
        "continue": "Wesprzyj przez PayPal"
    },
    "pt": {
        "nav": "Doar",
        "page_title": "Apoiar o Open Wifi",
        "subtitle": "O Open Wifi é um projeto gratuito e de código aberto. O teu apoio ajuda a tornar possível a sua continuação e desenvolvimento.",
        "card_title": "Porque é que os donativos ajudam",
        "card_text": "Os donativos ajudam a apoiar o tempo e o trabalho necessários para manter o Open Wifi, melhorar os diagnósticos, corrigir erros e adicionar funcionalidades. Assim, o projeto pode continuar gratuito e de código aberto para todos.",
        "thanks": "Obrigado por utilizar o Open Wifi e por considerar apoiar o seu desenvolvimento.",
        "button": "Doar",
        "dialog_title": "Antes de continuar",
        "dialog_intro": "Obrigado por considerar fazer um donativo ao Open Wifi!",
        "disclaimer_title": "Leia antes de fazer um donativo",
        "disclaimer_1": "Os donativos são voluntários. Não constituem uma compra nem o pagamento de um produto ou serviço.",
        "disclaimer_2": "Um donativo não garante funcionalidades específicas, apoio pessoal ou um calendário de desenvolvimento definido.",
        "disclaimer_3": "Os pagamentos são processados pelo PayPal. A conta PayPal e a gestão dos pagamentos são feitas pelos meus pais.",
        "disclaimer_4": "Vai sair do Open Wifi e o PayPal será aberto no navegador. Reveja as informações do PayPal antes de confirmar. O Open Wifi não recolhe dados de pagamento.",
        "cancel": "Cancelar",
        "continue": "Doar com PayPal"
    },
    "tr": {
        "nav": "Bağış yap",
        "page_title": "Open Wifi'yi destekleyin",
        "subtitle": "Open Wifi ücretsiz ve açık kaynaklı bir projedir. Desteğiniz, geliştirme çalışmalarının sürdürülmesine yardımcı olur.",
        "card_title": "Bağışlar neden önemli?",
        "card_text": "Bağışlar; Open Wifi'nin bakımını yapmak, tanılamayı geliştirmek, hataları düzeltmek ve yeni özellikler eklemek için gereken zaman ve emeği destekler. Böylece proje herkes için ücretsiz ve açık kaynaklı kalabilir.",
        "thanks": "Open Wifi'yi kullandığınız ve geliştirilmesini desteklemeyi düşündüğünüz için teşekkürler.",
        "button": "Bağış yap",
        "dialog_title": "Devam etmeden önce",
        "dialog_intro": "Open Wifi'ye bağış yapmayı düşündüğünüz için teşekkürler!",
        "disclaimer_title": "Bağış yapmadan önce lütfen okuyun",
        "disclaimer_1": "Bağışlar gönüllüdür. Bir ürün veya hizmet satın alma ya da ödeme anlamına gelmez.",
        "disclaimer_2": "Bağış, belirli özellikleri, kişisel desteği veya kesin bir geliştirme takvimini garanti etmez.",
        "disclaimer_3": "Ödemeler PayPal üzerinden işlenir. PayPal hesabı ve ödeme yönetimi ebeveynlerim tarafından yürütülür.",
        "disclaimer_4": "Open Wifi'den ayrılarak tarayıcınızda PayPal'ı açacaksınız. Onaylamadan önce PayPal bilgilerini inceleyin. Open Wifi ödeme bilgilerini toplamaz.",
        "cancel": "İptal",
        "continue": "PayPal ile bağış yap"
    }
}




class AnimatedCard(QFrame):
    """Lightweight card; hover styling is handled by Qt stylesheets."""

    def __init__(self, parent=None):
        super().__init__(parent)


class NetworkInfoWorker(QThread):
    result_ready = Signal(dict)

    def run(self):
        # Read Wi-Fi details without blocking the first window paint.
        network = get_network_info()
        network["radio"] = get_advanced_wifi_info()
        self.result_ready.emit(network)


class DiagnosticWorker(QThread):
    result_ready = Signal(dict, dict)

    def __init__(self, host):
        super().__init__()
        self.host = host

    def run(self):
        # Keep network checks off the UI thread.
        network = get_network_info()
        network["radio"] = get_advanced_wifi_info()
        self.result_ready.emit(network, run_diagnosis(self.host))



LOAD_TEST_TEXT = {"en":{"title":"Latency under load","desc":"Compare idle latency with latency during a short download test (up to 20 MB).","button":"Run load test","running":"Running download load test…","idle":"Idle latency","loaded":"Latency under load","delta":"Latency increase","rating":"Assessment","good":"Small increase — your connection handles this load well.","moderate":"Moderate increase — real-time apps may feel slower during downloads.","high":"Large increase — possible bufferbloat. Large downloads may noticeably affect gaming and calls.","failed":"The load test could not complete. Check your connection and try again.","note":"This test downloads up to 20 MB from Cloudflare. Run it only when you are comfortable using mobile/data bandwidth."},"de":{"title":"Latenz unter Last","desc":"Vergleiche die Leerlauf-Latenz mit der Latenz während eines kurzen Downloadtests (bis zu 20 MB).","button":"Lasttest starten","running":"Download-Lasttest läuft…","idle":"Leerlauf-Latenz","loaded":"Latenz unter Last","delta":"Latenzanstieg","rating":"Bewertung","good":"Geringer Anstieg – deine Verbindung kommt mit dieser Last gut zurecht.","moderate":"Mittlerer Anstieg – Echtzeitanwendungen können bei Downloads langsamer reagieren.","high":"Starker Anstieg – mögliches Bufferbloat. Große Downloads können Gaming und Gespräche deutlich beeinträchtigen.","failed":"Der Lasttest konnte nicht abgeschlossen werden. Prüfe deine Verbindung und versuche es erneut.","note":"Dieser Test lädt bis zu 20 MB von Cloudflare herunter. Starte ihn nur, wenn der Datenverbrauch für dich in Ordnung ist."}}

class LoadTestWorker(QThread):
    result_ready = Signal(dict)

    def __init__(self, host):
        super().__init__()
        self.host = host

    def run(self):
        from open_wifi.diagnostics import run_load_test
        self.result_ready.emit(run_load_test(self.host))


class SpeedTestWorker(QThread):
    result_ready = Signal(dict)

    def run(self):
        self.result_ready.emit(run_speed_test())


class MonitorWorker(QThread):
    result_ready = Signal(dict)

    def __init__(self, host):
        super().__init__()
        self.host = host

    def run(self):
        from open_wifi.diagnostics import ping_host
        self.result_ready.emit(ping_host(self.host, count=1))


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
        self.network = {
            "connection": "Unknown",
            "ssid": None,
            "signal_percent": None,
            "signal_dbm": None,
        }
        self.last_ping = None
        self.last_load = None
        self.last_speed = None
        import json
        try:
            self.monitor_history = json.loads(self.settings.value("monitor_history", "[]"))
            if not isinstance(self.monitor_history, list):
                self.monitor_history = []
        except (ValueError, TypeError):
            self.monitor_history = []
        self.monitor_timer = QTimer(self)
        self.monitor_timer.setInterval(2500)
        self.monitor_timer.timeout.connect(self.monitor_tick)
        self.monitor_running = False
        self.setMinimumSize(980, 690)
        self.resize(1180, 820)
        self.setup_ui()
        self.translate_ui()
        self.apply_theme()
        self.set_page(0)

        # Start Wi-Fi discovery after the UI is constructed, in a background thread.
        self.network_worker = NetworkInfoWorker(self)
        self.network_worker.result_ready.connect(self.update_network_info)
        self.network_worker.start()

    def update_network_info(self, network):
        self.network = network
        self.show_network()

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

        self.donate_nav = QPushButton("♥   Donate")
        self.donate_nav.setObjectName("navButton")
        self.donate_nav.setCheckable(True)
        self.donate_nav.clicked.connect(lambda: self.set_page(1))
        side_layout.addWidget(self.donate_nav)

        self.settings_nav = QPushButton("⚙   Settings")
        self.settings_nav.setObjectName("navButton")
        self.settings_nav.setCheckable(True)
        self.settings_nav.clicked.connect(lambda: self.set_page(2))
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
        topbar.addWidget(self.status_dot)
        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        topbar.addWidget(self.status_label)
        content_layout.addLayout(topbar)

        self.pages = QStackedWidget()
        self.pages.setObjectName("pages")
        overview_scroll = QScrollArea()
        overview_scroll.setWidgetResizable(True)
        overview_scroll.setFrameShape(QFrame.NoFrame)
        overview_scroll.setWidget(self.build_overview_page())
        self.pages.addWidget(overview_scroll)
        self.pages.addWidget(self.build_donate_page())
        self.pages.addWidget(self.build_settings_page())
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

        load_card = AnimatedCard()
        load_card.setObjectName("panel")
        load_layout = QVBoxLayout(load_card)
        load_layout.setContentsMargins(16, 13, 16, 13)
        load_layout.setSpacing(7)
        load_head = QHBoxLayout()
        self.load_title = QLabel()
        self.load_title.setObjectName("sectionTitle")
        load_head.addWidget(self.load_title, 1)
        self.load_button = QPushButton()
        self.load_button.setObjectName("secondary")
        self.load_button.clicked.connect(self.start_load_test)
        load_head.addWidget(self.load_button)
        load_layout.addLayout(load_head)
        self.load_description = QLabel()
        self.load_description.setObjectName("muted")
        self.load_description.setWordWrap(True)
        load_layout.addWidget(self.load_description)
        self.load_output = QLabel()
        self.load_output.setObjectName("networkDetails")
        self.load_output.setWordWrap(True)
        load_layout.addWidget(self.load_output)
        layout.addWidget(load_card)

        advanced_card = AnimatedCard()
        advanced_card.setObjectName("panel")
        advanced_layout = QVBoxLayout(advanced_card)
        advanced_layout.setContentsMargins(16, 13, 16, 13)
        advanced_layout.setSpacing(8)
        advanced_head = QHBoxLayout()
        self.monitor_title = QLabel("Live monitoring")
        self.monitor_title.setObjectName("sectionTitle")
        advanced_head.addWidget(self.monitor_title, 1)
        self.monitor_button = QPushButton("Start monitoring")
        self.monitor_button.setObjectName("secondary")
        self.monitor_button.clicked.connect(self.toggle_monitor)
        advanced_head.addWidget(self.monitor_button)
        self.speed_button = QPushButton("Speed test")
        self.speed_button.setObjectName("secondary")
        self.speed_button.clicked.connect(self.start_speed_test)
        advanced_head.addWidget(self.speed_button)
        self.export_button = QPushButton("Export report")
        self.export_button.setObjectName("secondary")
        self.export_button.clicked.connect(self.export_report)
        advanced_head.addWidget(self.export_button)
        advanced_layout.addLayout(advanced_head)
        self.monitor_output = QLabel("Live ping history will appear here.")
        self.monitor_output.setObjectName("networkDetails")
        self.monitor_output.setWordWrap(True)
        advanced_layout.addWidget(self.monitor_output)
        self.speed_output = QLabel("Optional speed test; uses internet data.")
        self.speed_output.setObjectName("muted")
        self.speed_output.setWordWrap(True)
        advanced_layout.addWidget(self.speed_output)
        layout.addWidget(advanced_card)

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

    def build_donate_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)

        hero = AnimatedCard()
        hero.setObjectName("panel")
        hero_layout = QVBoxLayout(hero)
        hero_layout.setContentsMargins(28, 30, 28, 28)
        hero_layout.setSpacing(12)

        self.donate_icon = QLabel("♥")
        self.donate_icon.setObjectName("donateIcon")
        self.donate_icon.setAlignment(Qt.AlignCenter)
        hero_layout.addWidget(self.donate_icon)

        self.donate_title = QLabel()
        self.donate_title.setObjectName("donateTitle")
        self.donate_title.setAlignment(Qt.AlignCenter)
        hero_layout.addWidget(self.donate_title)

        self.donate_subtitle = QLabel()
        self.donate_subtitle.setObjectName("donateSubtitle")
        self.donate_subtitle.setAlignment(Qt.AlignCenter)
        self.donate_subtitle.setWordWrap(True)
        hero_layout.addWidget(self.donate_subtitle)
        layout.addWidget(hero)

        info = AnimatedCard()
        info.setObjectName("panel")
        info_layout = QVBoxLayout(info)
        info_layout.setContentsMargins(20, 18, 20, 18)
        info_layout.setSpacing(8)

        self.donate_card_title = QLabel()
        self.donate_card_title.setObjectName("sectionTitle")
        info_layout.addWidget(self.donate_card_title)

        self.donate_card_text = QLabel()
        self.donate_card_text.setObjectName("muted")
        self.donate_card_text.setWordWrap(True)
        info_layout.addWidget(self.donate_card_text)
        layout.addWidget(info)

        layout.addStretch(1)

        self.donate_thanks = QLabel()
        self.donate_thanks.setObjectName("donateThanks")
        self.donate_thanks.setAlignment(Qt.AlignCenter)
        self.donate_thanks.setWordWrap(True)
        layout.addWidget(self.donate_thanks)

        button_row = QHBoxLayout()
        button_row.addStretch(1)
        self.donate_button = QPushButton()
        self.donate_button.setObjectName("primary")
        self.donate_button.setMinimumWidth(190)
        self.donate_button.clicked.connect(self.open_donate_dialog)
        button_row.addWidget(self.donate_button)
        button_row.addStretch(1)
        layout.addLayout(button_row)
        return page

    def open_donate_dialog(self):
        text = DONATE_TEXT[self.lang]
        dialog = QDialog(self)
        dialog.setObjectName("donateDialog")
        dialog.setWindowTitle(text["dialog_title"])
        dialog.setMinimumWidth(500)
        dialog.setMaximumWidth(560)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(12)

        intro = QLabel(text["dialog_intro"])
        intro.setObjectName("donateDialogTitle")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        disclaimer_title = QLabel(text["disclaimer_title"])
        disclaimer_title.setObjectName("sectionTitle")
        layout.addWidget(disclaimer_title)

        disclaimer_text = "\n\n".join(
            "• " + text[f"disclaimer_{number}"] for number in range(1, 5)
        )
        disclaimer = QLabel(disclaimer_text)
        disclaimer.setObjectName("muted")
        disclaimer.setWordWrap(True)
        disclaimer.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(disclaimer)

        buttons = QHBoxLayout()
        buttons.addStretch(1)

        cancel_button = QPushButton(text["cancel"])
        cancel_button.setObjectName("secondary")
        cancel_button.clicked.connect(dialog.reject)
        buttons.addWidget(cancel_button)

        continue_button = QPushButton(text["continue"])
        continue_button.setObjectName("primary")
        continue_button.clicked.connect(dialog.accept)
        buttons.addWidget(continue_button)
        layout.addLayout(buttons)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            QDesktopServices.openUrl(QUrl("https://www.paypal.me/SimonWaltherDev"))

    def translate_ui(self):
        text = TEXT[self.lang]
        self.setWindowTitle(text["title"])
        self.overview_nav.setText("▦   " + text["nav_overview"])
        self.donate_nav.setText("♥   " + DONATE_TEXT[self.lang]["nav"])
        self.settings_nav.setText("⚙   " + text["nav_settings"])
        self.footer.setText(text["footer"])

        donate_text = DONATE_TEXT[self.lang]
        self.donate_title.setText(donate_text["page_title"])
        self.donate_subtitle.setText(donate_text["subtitle"])
        self.donate_card_title.setText(donate_text["card_title"])
        self.donate_card_text.setText(donate_text["card_text"])
        self.donate_thanks.setText(donate_text["thanks"])
        self.donate_button.setText(donate_text["button"])
        self.overview_subtitle.setText(text["overview_subtitle"])
        load_text = LOAD_TEST_TEXT.get(self.lang, LOAD_TEST_TEXT["en"])
        self.load_title.setText(load_text["title"])
        self.load_description.setText(load_text["desc"] + "\n" + load_text["note"])
        self.load_button.setText(load_text["button"])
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

        page_titles = {
            0: text["overview_title"],
            1: DONATE_TEXT[self.lang]["page_title"],
            2: text["settings_title"],
        }
        self.page_heading.setText(page_titles.get(self.pages.currentIndex(), text["overview_title"]))
        self.status_label.setText(text["ready"])
        self.show_network()
        if self.last_ping is not None:
            self.render_results(self.last_ping)

    def show_network(self):
        text = TEXT[self.lang]
        ssid = self.network.get("ssid") or text["unknown"]
        connection = self.network.get("connection") or text["unknown"]
        details = f'{text["adapter"]}:  {connection}\n{text["ssid"]}:  {ssid}'
        radio = self.network.get("radio", {})
        radio_labels = (("band", "Band"), ("channel", "Channel"), ("radio_type", "Wi-Fi standard"))
        radio_values = [f"{label}: {radio[key]}" for key, label in radio_labels if radio.get(key) is not None]
        if radio_values:
            details += "\n" + "  |  ".join(radio_values)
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
        self.donate_nav.setChecked(index == 1)
        self.settings_nav.setChecked(index == 2)
        text = TEXT[self.lang]
        page_titles = {
            0: text["overview_title"],
            1: DONATE_TEXT[self.lang]["page_title"],
            2: text["settings_title"],
        }
        self.page_heading.setText(page_titles.get(index, text["overview_title"]))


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
            QLabel#donateIcon {{ color:{accent}; font-size:42px; font-weight:800; }}
            QLabel#donateTitle {{ color:{fg}; font-size:25px; font-weight:800; }}
            QLabel#donateSubtitle {{ color:{muted}; font-size:14px; }}
            QLabel#donateThanks {{ color:{muted}; font-size:12px; }}
            QLabel#donateDialogTitle {{ color:{fg}; font-size:17px; font-weight:750; }}
            QFrame#panel, QFrame#metricCard {{
                background:{panel}; border:1px solid {border}; border-radius:10px;
            }}
            QFrame#panel:hover, QFrame#metricCard:hover {{
                border:1px solid {accent};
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
            QPushButton#secondary {{
                background:transparent; color:{fg}; border:1px solid {border};
                border-radius:7px; padding:10px 16px; font-weight:650;
            }}
            QPushButton#secondary:hover {{ background:{panel}; }}
            QDialog#donateDialog {{ background:{bg}; color:{fg}; }}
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
        self.output.setPlainText(TEXT[self.lang]["checking"])
        self.worker = DiagnosticWorker(host)
        self.worker.result_ready.connect(self.show_results)
        self.worker.finished.connect(lambda: self.scan_button.setEnabled(True))
        self.worker.start()

    def start_load_test(self):
        host = self.target_input.text().strip()
        if not validate_host(host):
            self.load_output.setText(TEXT[self.lang]["invalid_host"])
            self.target_input.setFocus()
            return
        self.load_button.setEnabled(False)
        load_text = LOAD_TEST_TEXT.get(self.lang, LOAD_TEST_TEXT["en"])
        self.load_output.setText(load_text["running"])
        self.load_worker = LoadTestWorker(host)
        self.load_worker.result_ready.connect(self.show_load_test)
        self.load_worker.finished.connect(lambda: self.load_button.setEnabled(True))
        self.load_worker.start()

    def show_load_test(self, result):
        self.last_load = result
        load_text = LOAD_TEST_TEXT.get(self.lang, LOAD_TEST_TEXT["en"])
        idle = result.get("idle_ms")
        loaded = result.get("loaded_ms")
        if idle is None or loaded is None:
            self.load_output.setText(load_text["failed"])
            return
        increase = max(0.0, loaded - idle)
        if increase < 30:
            assessment = load_text["good"]
        elif increase < 100:
            assessment = load_text["moderate"]
        else:
            assessment = load_text["high"]
        self.load_output.setText(
            f'{load_text["idle"]}: {idle:.1f} ms   |   '
            f'{load_text["loaded"]}: {loaded:.1f} ms   |   '
            f'{load_text["delta"]}: +{increase:.1f} ms\\n'
            f'{load_text["rating"]}: {assessment}'
        )


    def toggle_monitor(self):
        self.monitor_running = not self.monitor_running
        if self.monitor_running:
            self.monitor_button.setText("Stop monitoring")
            self.monitor_tick()
            self.monitor_timer.start()
        else:
            self.monitor_timer.stop()
            self.monitor_button.setText("Start monitoring")

    def monitor_tick(self):
        if not self.monitor_running:
            return
        if hasattr(self, "monitor_worker") and self.monitor_worker.isRunning():
            return
        host = self.target_input.text().strip()
        if not validate_host(host):
            self.monitor_output.setText(TEXT[self.lang]["invalid_host"])
            return
        self.monitor_worker = MonitorWorker(host)
        self.monitor_worker.result_ready.connect(self.update_monitor_sample)
        self.monitor_worker.start()

    def update_monitor_sample(self, result):
        import json
        from datetime import datetime
        sample = {"time": datetime.now().isoformat(timespec="seconds"),
                  "ping_ms": result.get("avg_ms"), "loss_percent": result.get("loss_percent")}
        self.monitor_history.append(sample)
        self.monitor_history = self.monitor_history[-100:]
        self.settings.setValue("monitor_history", json.dumps(self.monitor_history))
        valid = [item["ping_ms"] for item in self.monitor_history if item.get("ping_ms") is not None]
        if valid:
            bars = " ".join("▁▂▃▄▅▆▇█"[min(7, int(value / max(1, max(valid)) * 7))] for value in valid[-32:])
            self.monitor_output.setText(f"Live ping: {valid[-1]:.1f} ms  |  Samples: {len(valid)}\n{bars}")
            if valid[-1] >= 150:
                self.status_label.setText("High latency detected")
        else:
            self.monitor_output.setText("No ping replies. The target may filter ICMP.")

    def start_speed_test(self):
        self.speed_button.setEnabled(False)
        self.speed_output.setText("Testing download and upload speed… Up to 9 MB of data.")
        self.speed_worker = SpeedTestWorker()
        self.speed_worker.result_ready.connect(self.show_speed_test)
        self.speed_worker.finished.connect(lambda: self.speed_button.setEnabled(True))
        self.speed_worker.start()

    def show_speed_test(self, result):
        self.last_speed = result
        down, up = result.get("download_mbps"), result.get("upload_mbps")
        if down is None:
            self.speed_output.setText("Speed test failed. Check your connection and try again.")
        else:
            upload_text = f"{up:.1f} Mbps" if up is not None else "unavailable"
            self.speed_output.setText(f"Download: {down:.1f} Mbps  |  Upload: {upload_text}")
        if self.last_ping:
            self.render_results(self.last_ping)

    def export_report(self):
        if not self.last_ping:
            self.output.setPlainText("Run a connection analysis before exporting a report.")
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export diagnostic report", "Open-Wifi-report.json", "JSON report (*.json)")
        if not path:
            return
        import json
        payload = report_payload(self.last_ping, self.network, self.last_load, self.last_speed, self.monitor_history)
        try:
            with open(path, "w", encoding="utf-8") as report_file:
                json.dump(payload, report_file, ensure_ascii=False, indent=2)
            self.status_label.setText("Report exported")
        except OSError as exc:
            self.output.setPlainText(f"Could not export report: {exc}")

    def show_results(self, network, result):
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
        smart = build_smart_analysis(ping, self.network, self.last_load, self.last_speed)
        lines.extend(["", "SMART ANALYSIS", *("• " + item[1] for item in smart)])
        self.output.setPlainText("\n".join(lines))
