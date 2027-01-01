import sys
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QPlainTextEdit,
    QLabel,
    QPushButton,
    QLineEdit,
    QFileDialog,
    QCheckBox,
    QProgressBar,
    QWidget,
    QMessageBox,
    QFileDialog
    )

from PySide6.QtCore import QFile, QIODevice, QThread
from PySide6.QtGui import QIcon
from PySide6.QtUiTools import QUiLoader
from scraper import ScrapingWorker
import requests
from config import *
import threading


class App(QMainWindow):

    def __init__(self):
        super().__init__()

        app_dir = (
            Path(sys.executable).resolve().parent
            if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parent
        )
        ui_path = app_dir / "scraping_app.ui"
        icon_path = app_dir / APP_ICON_PATH
        icon = QIcon(str(icon_path))
        if icon.isNull():
            raise FileNotFoundError(f"Unable to load application icon: {icon_path}")

        application = QApplication.instance()
        if application is not None:
            application.setWindowIcon(icon)
        self.setWindowIcon(icon)

        self.scrapper = None
        self.isPaused = False
        self.worker = None
        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.data = {}

        loader = QUiLoader()
        ui_file = QFile(str(ui_path))

        if not ui_file.open(QIODevice.OpenModeFlag.ReadOnly):
            raise FileNotFoundError(
                f"Unable to open UI file '{ui_path}': {ui_file.errorString()}"
            )
        try:
            self.ui = loader.load(ui_file)
        finally:
            ui_file.close()

        if self.ui is None:
            raise RuntimeError(f"Failed to load UI file: {ui_path}")

        self.resize(self.ui.size())
        self.setCentralWidget(self.ui)
        

        # Configure QT elements
        self._configure_fields()
        self._setup_connections()

        self.log("[INFO] Welcome to EasySrape, a scraping application designed for shopping websites.")
        self.log("[INFO] You can find the source code at the following URL : https://api.github.com/repos/Fleyde/Scrapping/")

        self.log("")


    def _configure_fields(self):
        # --- HTML Configuration ---
        self.mainAddressEdit = self.ui.findChild(QLineEdit, "mainAddressEdit")
        self.productsKeyEdit = self.ui.findChild(QLineEdit, "productsKeyEdit")

        self.nameTagEdit = self.ui.findChild(QLineEdit, "nameTagEdit")
        self.nameClassEdit = self.ui.findChild(QLineEdit, "nameClassEdit")

        self.priceTagEdit = self.ui.findChild(QLineEdit, "priceTagEdit")
        self.priceClassEdit = self.ui.findChild(QLineEdit, "priceClassEdit")

        self.descriptionTagEdit = self.ui.findChild(QLineEdit, "descriptionTagEdit")
        self.descriptionClassEdit = self.ui.findChild(QLineEdit, "descriptionClassEdit")

        # --- Files Configuration ---
        self.dbPathEdit = self.ui.findChild(QLineEdit, "dbPathEdit")
        self.csvPathEdit = self.ui.findChild(QLineEdit, "csvPathEdit")

        # --- Options ---
        self.forceScrapingCheckBox = self.ui.findChild(
            QCheckBox, "forceScrapingCheckBox"
        )

        self.scrap_warning_message = self.ui.findChild(
            QLabel, "forceWarningLabel"
        )

        # --- Scraping Control ---
        self.startButton = self.ui.findChild(QPushButton, "startButton")
        self.pauseButton = self.ui.findChild(QPushButton, "pauseButton")
        self.stopButton = self.ui.findChild(QPushButton, "stopButton")

        # --- Progression ---
        self.progressBar = self.ui.findChild(QProgressBar, "progressBar")
        self.progressLabel = self.ui.findChild(QLabel, "progressLabel")
        self.progressContainer = self.ui.findChild(QWidget, "progressContainer")

        # --- Logs ---
        self.logTextEdit = self.ui.findChild(QPlainTextEdit, "logTextEdit")



    def _setup_connections(self):

        # --- Buttons configuration ---
        self.dbBrowseButton = self.ui.findChild(QPushButton, "dbBrowseButton")
        self.csvBrowseButton = self.ui.findChild(QPushButton, "csvBrowseButton")

        self.dbCreateButton = self.ui.findChild(QPushButton, "dbCreateButton")
        self.csvCreateButton = self.ui.findChild(QPushButton, "csvCreateButton")

        self.dbClearButton = self.ui.findChild(QPushButton, "dbClearButton")
        self.csvClearButton = self.ui.findChild(QPushButton, "csvClearButton")

        # File selection
        self.dbBrowseButton.clicked.connect(self.browse_db)
        self.csvBrowseButton.clicked.connect(self.browse_csv)

        # File creation
        self.dbCreateButton.clicked.connect(self.create_db)
        self.csvCreateButton.clicked.connect(self.create_csv)

        # File deletion
        self.dbClearButton.clicked.connect(self.clear_db)
        self.csvClearButton.clicked.connect(self.clear_csv)

        field_help = [
            (
                "mainAddressInfoButton",
                "Main page URL",
                "Enter the full URL of the product listing or catalog page. "
                "The page should contain links to the products you want to scrape.",
            ),
            (
                "productsKeyInfoButton",
                "Product link class",
                "Enter the class name attached to each product link element "
                "on the listing page. The element must have an href attribute. "
                "Use the class name only, without a leading dot "
                "(for example, product-link).",
            ),
            (
                "nameTagInfoButton",
                "Product name tag",
                "Enter the HTML tag containing the product name on a product "
                "page, such as h1. Do not include angle brackets.",
            ),
            (
                "nameClassInfoButton",
                "Product name class",
                "Enter the class name on the element containing the product "
                "name. Use the class name only, without a leading dot.",
            ),
            (
                "priceTagInfoButton",
                "Product price tag",
                "Enter the HTML tag containing the product price on a product "
                "page, such as span. Do not include angle brackets.",
            ),
            (
                "priceClassInfoButton",
                "Product price class",
                "Enter the class name on the element containing the product "
                "price. Use the class name only, without a leading dot.",
            ),
            (
                "descriptionTagInfoButton",
                "Product description tag",
                "Enter the HTML tag containing the product description on a "
                "product page, such as p or div. Do not include angle brackets.",
            ),
            (
                "descriptionClassInfoButton",
                "Product description class",
                "Enter the class name on the element containing the product "
                "description. Use the class name only, without a leading dot.",
            ),
        ]
        for object_name, title, message in field_help:
            button = self.ui.findChild(QPushButton, object_name)
            button.clicked.connect(
                lambda _checked=False, title=title, message=message:
                    self._show_field_help(title, message)
            )

        # --- Control buttons ---
        self.startButton.clicked.connect(self.on_submit)
        self.pauseButton.clicked.connect(self.pause_scraping)
        self.stopButton.clicked.connect(self.stop_scraping)

        # --- Options ---
        self.forceScrapingCheckBox.toggled.connect(
            self.update_force_warning
        )

    def _show_field_help(self, title, message):
        QMessageBox.information(self, title, message)

    def start_scraping_thread(self):
        self.stop_event.clear()
        self.pause_event.set()
        self.isPaused = False
        self.pauseButton.setText("⏸️ Pause Scraping")
        self.progressBar.setValue(0)
        self.progressLabel.setText("0 / 0 products processed")
        self.progressContainer.setVisible(False)

        self.thread = QThread(self)

        self.worker = ScrapingWorker(
            data = self.data,
            stopEvent=self.stop_event,
            pauseEvent=self.pause_event
        )

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)

        self.worker.log_signal.connect(self.log)
        self.worker.progress_signal.connect(self.update_progress)
        self.worker.error.connect(self.reset_buttons_state)

        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.reset_buttons_state)
        self.worker.finished.connect(self.worker.deleteLater)

        self.thread.finished.connect(self.thread.deleteLater)

        self.thread.start()


    def log(self, message):
            self.logTextEdit.appendPlainText(str(message))

            scrollbar = self.logTextEdit.verticalScrollBar()
            scrollbar.setValue(scrollbar.maximum())

    def reset_buttons_state(self):
        self.startButton.setEnabled(True)
        self.stopButton.setEnabled(False)
        self.pauseButton.setEnabled(False)
        self.isPaused = False
        self.pauseButton.setText("⏸️ Pause Scraping")

    def update_progress(self, current, total):
        self.progressBar.setRange(0, total)
        self.progressBar.setValue(current)
        self.progressLabel.setText(
            f"{current} / {total} products processed"
        )
        self.progressContainer.setVisible(True)

    def check_latest_version(self):
            self.log("[INFO] Checking for updates ...")
            try:
                response = requests.get("https://api.github.com/repos/Fleyde/Scrapping/releases/latest")
                if response.status_code != 200:
                    self.log(f"\n[ERROR] Unable to check for lastest version on https://github.com/Fleyde/Scrapping/releases: {response.status_code}")
                    return
                latest_version = response.json()['tag_name'][1:]
                if latest_version != APP_VERSION:
                    new_version_message = f"A new version {latest_version} is availabe on GitHub : https://github.com/Fleyde/Scrapping/releases"
                    self.log("[INFO] " + new_version_message)
                    self.log(f"[INFO] You are currently using version {APP_VERSION}")
                    QMessageBox.information(
                        self,
                        "Update available",
                        new_version_message,
                    )
                    return
                self.log("[INFO] Your application is up to date.")
            except Exception as e:
                self.log(f"[INFO] Impossible de vérifier la version : {e}")
             


    def on_submit(self):
        self.startButton.setEnabled(False)
        self.stopButton.setEnabled(True)
        self.pauseButton.setEnabled(True)

        self.data = {
            "mainAddress": self.mainAddressEdit.text(),
            "productsKey": self.productsKeyEdit.text(),
            "nameTag": self.nameTagEdit.text(),
            "nameClass": self.nameClassEdit.text(),
            "priceTag": self.priceTagEdit.text(),
            "priceClass": self.priceClassEdit.text(),
            "descriptionTag": self.descriptionTagEdit.text(),
            "descriptionClass": self.descriptionClassEdit.text(),
            "dbPath": self.dbPathEdit.text(),
            "csvPath": self.csvPathEdit.text(),
            "forceScraping": self.forceScrapingCheckBox.isChecked()
        }

        self.log("\n[INFO] Scraping will start with the following configuration :")
        for key, value in self.data.items():
            if key == "forceScraping":
                if value:
                    self.log(f"  → {key}: {value}")
                    self.log("\n[WARNING] You are using the ForceScraping option. Make sure you know what you are doing.")
                else:
                    value = False
                    self.log(f"  → {key}: {value}")
            elif value:
                self.log(f"  → {key}: {value}")
            elif key == "dbPath" or key == "csvPath":
                self.log(f"  → {key}: -- Not specified. The data will not be saved to this file. --")
            else:
                self.log(f"\n[ERROR] Missing field. You forgot to specify '{key}'. Please check the configuration.")
                # messagebox.showwarning("Field required", "Please enter all required information before starting the program.")
                self.reset_buttons_state()
                return


        self.log("\n[INFO] Starting scraping ...")

        self.start_scraping_thread()


    def browse_db(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select a database file",
            "",
            "Database files (*.db *.sqlite *.sqlite3);;All files (*)"
        )

        if file_path:
            self.dbPathEdit.setText(file_path)

    def browse_csv(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select a CSV file",
            "",
            "CSV files (*.csv);;All files (*)"
        )
        
        if file_path:
            self.csvPathEdit.setText(file_path)


    def create_file(self, line_edit, file_type):
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Create file",
            "",
            file_type
        )

        if file_path:
            with open(file_path, "w"):
                pass
            line_edit.setText(file_path)

    def create_db(self):
        self.create_file(
            self.dbPathEdit,
            "Database files (*.db)"
        )

    def create_csv(self):
        self.create_file(
            self.csvPathEdit,
            "CSV files (*.csv)"
        )

    def clear_db(self):
        self.dbPathEdit.clear()

    def clear_csv(self):
        self.csvPathEdit.clear()

    def pause_scraping(self):
        if (self.isPaused):
            self.pauseButton.setText("⏸️ Pause Scraping")
            self.log("[INFO] Scraping was resumed by the user.")
            if self.worker:
                self.worker.resume_scraping_thread()
        else:
            self.pauseButton.setText("⏸️ Resume Scraping")
            self.log("\n[INFO] Scraping was paused by the user.\n")
            if self.worker:
                self.worker.pause_scraping_thread()

        self.isPaused = not self.isPaused

    def stop_scraping(self):
        self.stopButton.setEnabled(False)
        self.pauseButton.setEnabled(False)
        self.pauseButton.setText("⏸️ Pause Scraping")
        self.isPaused = False
        self.log("[INFO] Scrapping has been stopped by the user.")

        if self.worker:
            self.worker.stop_scraping_thread()
        else:
            self.reset_buttons_state()

    def update_force_warning(self, checked):
        self.scrap_warning_message.setProperty("visible", checked)

    

    