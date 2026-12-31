from pathlib import Path
from cx_Freeze import setup, Executable
import sys, shutil
from config import *


project_root = Path(__file__).resolve().parent
playwright_browser_path = str(Path.home() / "AppData" / "Local" / "ms-playwright")

build_exe_options = {
    "packages": ["playwright", "asyncio", "tkinter", "playwright._impl"], 
    "include_files": [
        (str(project_root / "assets"), "assets"),
        (str(project_root / "scraping_app.ui"), "scraping_app.ui"),
        (playwright_browser_path, "ms-playwright")  
    ],
    "excludes": ["tkinter"] 
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    options={"build_exe": build_exe_options},
    executables=[Executable(APP_MAIN_FILE, base=base, icon=APP_ICON_PATH, target_name=APP_NAME)]
)
