############################################################################
#
# Main python file for scrapping app. Using libraries from requirement.txt
# EasyScrape - Not like gromoteur
# Martin Hugo
# 2025
#
############################################################################


import os
import sys

from PySide6.QtWidgets import QApplication
from window import App


if getattr(sys, 'frozen', False):
    base_path = os.path.dirname(sys.executable)
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(
        base_path, "ms-playwright"
    )
else:
    base_path = os.path.dirname(os.path.abspath(__file__))


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = App()
    window.show()
    window.check_latest_version()

    sys.exit(app.exec())
    