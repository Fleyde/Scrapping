from pathlib import Path
from cx_Freeze import setup, Executable
from cx_Freeze.command.build_exe import build_exe
import os
import shutil
import sys
from config import *


project_root = Path(__file__).resolve().parent


def get_playwright_browser_path():
    configured_path = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if configured_path == "0":
        raise RuntimeError(
            "Set PLAYWRIGHT_BROWSERS_PATH to the installed browser directory "
            "before building; the special value '0' is not a directory."
        )
    if configured_path:
        browser_path = Path(configured_path).expanduser()
    elif sys.platform == "win32":
        local_app_data = Path(
            os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")
        )
        browser_path = local_app_data / "ms-playwright"
    elif sys.platform == "darwin":
        browser_path = Path.home() / "Library" / "Caches" / "ms-playwright"
    else:
        cache_dir = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
        browser_path = cache_dir / "ms-playwright"

    if not browser_path.is_dir():
        raise FileNotFoundError(
            f"Playwright browser directory not found: {browser_path}. "
            "Install Chromium with 'python -m playwright install chromium' "
            "or set PLAYWRIGHT_BROWSERS_PATH to its directory."
        )
    return browser_path


playwright_browser_path = get_playwright_browser_path()


class BuildExe(build_exe):
    def run(self):
        super().run()
        destination = Path(self.build_exe) / "ms-playwright"
        shutil.copytree(
            playwright_browser_path,
            destination,
            dirs_exist_ok=True,
            symlinks=True,
        )


build_exe_options = {
    "packages": ["playwright", "asyncio", "tkinter", "playwright._impl"], 
    "include_files": [
        (str(project_root / "assets"), "assets"),
        (str(project_root / "scraping_app.ui"), "scraping_app.ui")
    ],
    "excludes": ["tkinter"] 
}

base = "Win32GUI" if sys.platform == "win32" else None

setup(
    name=APP_NAME,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    options={"build_exe": build_exe_options},
    cmdclass={"build_exe": BuildExe},
    executables=[
        Executable(
            APP_MAIN_FILE,
            base=base,
            icon=str(project_root / APP_ICON_PATH),
            target_name=APP_NAME,
        )
    ]
)
