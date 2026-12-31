# EasyScrape

EasyScrape is a desktop application designed to find, extract, and export product information from online shopping websites.

It uses a Qt graphical interface with PySide6, BeautifulSoup to parse HTML, and Playwright to load dynamic pages.

## Features

- Simple graphical interface with progress tracking and an operation log.
- Product link detection from a main URL and an HTML class.
- Configurable extraction of product names, prices, and descriptions.
- Export results to a CSV file.
- Save data to a SQLite database.
- Load pages with Chromium through Playwright.
- Optionally block images, stylesheets, and fonts to speed up requests.
- A "Force Scraping" option that adds a custom User-Agent.
- Visual controls for starting, pausing, and stopping operations.
- Automatic checks for new releases on GitHub.
- Build scripts for creating distributable applications with PyInstaller or cx_Freeze.

## How It Works

The application opens a main page, finds `<a>` links with the configured class, and visits each link to retrieve product data.

Each product is recorded with:

- its title;
- its price;
- its description;
- its URL;
- the extraction date.

The information can be saved to:

- a CSV file;
- a SQLite database;
- or both formats.

## Technologies

- Python
- PySide6 / Qt
- Playwright for Chromium
- BeautifulSoup
- Requests
- SQLite
- CSV
- PyInstaller
- cx_Freeze

## Requirements

- Python installed on your system.
- `pip` to install dependencies.
- An Internet connection for the websites being analyzed and for automatic update checks.
- Permission to scrape the target pages.

Before use, review the terms of the target website and any restrictions defined in its robots.txt file.

## Installation

Clone the repository and create a virtual environment:

```bash
git clone https://github.com/Fleyde/Scrapping.git
cd Scrapping

python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

Install the dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Install Chromium for Playwright:

```bash
playwright install chromium
```

## Running the Application

From the project root:

```bash
python main.py
```

The application loads its interface from `scraping_app.ui`.

## Usage

1. Enter the catalog's main URL in **Main Address**.
2. Enter the HTML class of the product links in **Products Key**.
3. Configure the HTML selectors for the product:
   - title tag and class;
   - price tag and class;
   - description tag and class.
4. Optionally select or create a CSV file.
5. Optionally select or create a SQLite database.
6. Start extraction using the button in the interface.

Example target: `https://www.watch.co.uk/`

### HTML Selectors

Information is found with `BeautifulSoup` from an HTML tag and a CSS class.

| Field | Example |
|---|---|
| Name tag | `h1` |
| Name class | `product-name` |
| Price tag | `span` |
| Price class | `price` |
| Description tag | `div` |
| Description class | `description` |

The exact tag and class names can be obtained from the browser's developer tools.

## Output Files

### CSV

The file is opened in append mode. Columns are separated by semicolons:

```text
Product Title;Price;Description;Product URL;Scrapping date
```

The file uses UTF-8 encoding.

### SQLite

The automatically created table is named `products`:

| Column | Type | Content |
|---|---|---|
| `id` | INTEGER | Auto-incremented identifier |
| `product_name` | TEXT | Product name |
| `html_content` | TEXT | HTML body text |
| `date_added` | DATE | ISO date |

## Building the Application

### With PyInstaller

On macOS:

```bash
pyinstaller --onedir --name EasyScrape \
  --add-data="assets:assets" \
  --add-data="scraping_app.ui:." \
  --icon=assets/icon.ico \
  --noconsole \
  main.py
```

On Windows, the `--add-data` separator is a semicolon:

```powershell
pyinstaller --onedir --name EasyScrape --add-data="assets;assets" --add-data="scraping_app.ui;." --icon=assets/icon.ico --noconsole main.py
```

The reusable macOS configuration is available in `EasyScrape.spec`:

```bash
pyinstaller EasyScrape.spec
```

### With cx_Freeze

Install the Playwright Chromium browser before building:

```bash
python -m playwright install chromium
```

The build uses the current platform's Playwright browser cache, or the directory
specified by `PLAYWRIGHT_BROWSERS_PATH`, and bundles it as `ms-playwright`.

Build the executable:

```bash
python setup.py build
```

The command can also explicitly target an output directory:

```bash
# Windows
python setup.py build_exe --build-exe build/Scraping
```

The build places `scraping_app.ui` next to the executable; keep it there when distributing the app.

The `setup.py` script reads the name, version, and description from `config.py`.

## Project Structure

```text
.
├── assets/             # Graphical resources
├── main.py             # Application entry point
├── window.py           # Main window and Qt connections
├── scraper.py          # Playwright/BeautifulSoup extraction
├── scraping_app.ui     # Qt Designer interface
├── config.py           # Name, version, and general configuration
├── setup.py            # cx_Freeze configuration
├── EasyScrape.spec     # PyInstaller configuration
├── requirements.txt    # Dependency versions
└── LICENSE             # Terms of use
```

## Configuration

The main constants are defined in `config.py`:

```python
APP_NAME = "EasyScrape"
APP_VERSION = "2.4.3"
APP_DESCRIPTION = "Application created to scrape websites and get informations about articles"
APP_ICON_PATH = "assets/icon.ico"
APP_MAIN_FILE = "main.py"
```

## Tests

No automated test framework is currently configured in the repository.

Before a release, at minimum verify:

1. launching with `python main.py`;
2. creating a CSV file;
3. creating a SQLite database;
4. extraction from an authorized page;
5. correct display of errors and logs;
6. building with PyInstaller or cx_Freeze;
7. the presence of `assets/` and `scraping_app.ui` in the package.

## Limitations

- The application depends on tags and classes present in the visited websites' HTML.
- A change in HTML structure can make the selectors outdated.
- Websites with anti-bot protection or automated request blocking may prevent extraction.
- Pause and stop actions should be used carefully: current operations may have already started before the requested action.
- The application does not override copyright, website terms of use, or access rules.

## License

This project is distributed under a personal, non-commercial license. Modification, redistribution, or commercial use is prohibited without prior written authorization.

See [LICENSE](LICENSE) for the complete terms.

For commercial requests: `hugospb67@gmail.com`

## Author

Martin Hugo

- GitHub : [Fleyde](https://github.com/Fleyde)
- Dépôt : [Fleyde/Scrapping](https://github.com/Fleyde/Scrapping)