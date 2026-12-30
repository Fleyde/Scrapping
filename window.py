import os

from PySide6.QtWidgets import QMainWindow, QPlainTextEdit, QLabel, QPushButton, QLineEdit, QCheckBox, QProgressBar
from PySide6.QtCore import QFile, QIODevice
from PySide6.QtUiTools import QUiLoader
from scraper import Scraper
import requests
from playwright.sync_api import sync_playwright
from config import *


class App(QMainWindow):

    def __init__(self):
        super().__init__()

        ui_path = os.path.join(
            os.path.dirname(__file__),
            "scraping_app.ui"
        )

        loader = QUiLoader()
        ui_file = QFile(ui_path)

        ui_file.open(QIODevice.OpenModeFlag.ReadOnly)
        self.ui = loader.load(ui_file)
        ui_file.close()

        self.setCentralWidget(self.ui)

        # Configure QT elements
        self._configure_fields()
        self._setup_connections()

        self.log("[INFO] Welcome to EasySrape, a scraping application designed for shopping websites.")
        self.log("[INFO] You can find the source code at the following URL : https://api.github.com/repos/Fleyde/Scrapping/")

        self.check_latest_version()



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

        # --- Control buttons ---
        self.startButton.clicked.connect(self.on_submit)
        self.pauseButton.clicked.connect(self.pause_scraping)
        self.stopButton.clicked.connect(self.stop_scraping)

        # --- Options ---
        self.forceScrapingCheckBox.toggled.connect(
            self.update_force_warning
        )


    def log(self, message):
            self.logTextEdit.appendPlainText(str(message))

    def check_latest_version(self):
            self.log("[INFO] Checking for updates ...")
            try:
                response = requests.get("https://api.github.com/repos/Fleyde/Scrapping/releases/latest")
                if response.status_code != 200:
                    self.log(f"\n[ERROR] Unable to check for lastest version on https://github.com/Fleyde/Scrapping/releases: {response.status_code}")
                    return
                latest_version = response.json()['tag_name'][1:]
                if latest_version != APP_VERSION:
                    new_version_message = "A new version is availabe on GitHub : https://github.com/Fleyde/Scrapping/releases"
                    self.log("[INFO] " + new_version_message)
                    return
                self.log("[INFO] Your application is up to date.")
            except Exception as e:
                self.log(f"[INFO] Impossible de vérifier la version : {e}")
             


    def on_submit(self):
        self.log("Starting scraping...")


    def browse_db(self):
        pass

    def browse_csv(self):
        pass

    def create_db(self):
        pass

    def create_csv(self):
        pass

    def clear_db(self):
        pass

    def clear_csv(self):
        pass

    def pause_scraping(self):
        pass

    def stop_scraping(self):
        pass

    def update_force_warning(self, checked):
        pass

    

    