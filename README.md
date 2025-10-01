# CTCABCE PDF Scraper and Data Mapper

Automated tool to scrape financial market daily reports from Central Tanshi website and extract fiscal data to Excel.

## Features

- **Automated PDF Download**: Navigates to the website, translates the page, and downloads the latest daily market report PDF
- **Intelligent Date Detection**: Automatically identifies and selects the most recent date (current or previous if unavailable)
- **Universal Data Extraction**: Extracts 財政 (Fiscal) data from the latest date column in any PDF
- **Excel Export**: Outputs data in standardized Excel format with proper headers

## Project Structure

```
CTCABCE/
├── orchestrator.py          # Main orchestrator script (runs entire workflow)
├── main.py                  # PDF scraper (downloads PDFs from website)
├── map.py                   # Data mapper (extracts data from PDFs)
├── requirements.txt         # Python dependencies
├── README.md               # This file
└── downloads/              # Downloaded PDFs and output Excel files
    ├── centdaily*.pdf      # Downloaded PDF files
    └── CTCABCE_MAPPED_DATA_*.xlsx  # Generated Excel files
```

## Installation

1. **Install Python** (3.8 or higher recommended)

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Ensure Chrome browser** is installed on your system

## Usage

### Option 1: Run Complete Workflow (Recommended)

Run the orchestrator to execute both scraping and mapping:

```bash
python orchestrator.py
```

This will:
1. Download the latest PDF from the website
2. Extract fiscal data from all PDFs in the downloads folder
3. Generate an Excel file with the mapped data

### Option 2: Run Individual Scripts

**Download PDFs only**:
```bash
python main.py
```

**Map existing PDFs to Excel**:
```bash
python map.py
```

## Configuration

### Headless Mode

To run the browser in headless mode (no GUI), edit `main.py`:

```python
HEADLESS = True  # Set to False to see the browser
```

### Download Location

PDFs are automatically saved to the `downloads` folder in the script directory.

## How It Works

### 1. PDF Download (`main.py`)

- Detects Chrome version from Windows registry
- Navigates to https://www.central-tanshi.com/market/short-termdaily.html
- Translates the page from Japanese to English
- Clicks "Past PDFs" → "2023-2025" to access the calendar
- Finds the most recent date with available PDF
- Downloads the PDF automatically

### 2. Data Mapping (`map.py`)

- Scans all PDFs in the downloads folder
- Identifies the main data table (資金需給)
- Finds the **rightmost (latest) date column** dynamically
- Extracts the **財政 (Fiscal)** value from that column
- Creates Excel with format:
  ```
  Row 1: [Empty] | CTCABCE.CURACCBALANCEFORECAST.JPN.B
  Row 2: [Empty] | Current account balance change estimates forecast
  Row 3: [Empty] | [Empty]
  Row 4+: [Date] | [Fiscal Value]
  ```

## Output

The script generates an Excel file: `CTCABCE_MAPPED_DATA_YYYYMMDD_HHMMSS.xlsx`

Example output:
```
| Date       | Fiscal |
|------------|--------|
| 2025-10-01 | -25200 |
| 2025-10-02 | -42000 |
```

## Troubleshooting

### Chrome Version Mismatch
- The script automatically detects your Chrome version
- If you see version errors, try updating Chrome to the latest version

### PDF Not Downloading
- Check your internet connection
- Verify the website is accessible
- Check the `downloads` folder permissions

### Data Not Extracted
- Ensure PDFs are in the `downloads` folder
- Verify PDFs are not corrupted
- Check that PDFs follow the expected format (資金需給 table with date columns)

### Excel File Permission Error
- Close any open Excel files before running the script
- Ensure you have write permissions to the `downloads` folder

## Technical Details

- **Language**: Python 3.8+
- **Browser Automation**: Undetected ChromeDriver (bypasses bot detection)
- **PDF Processing**: pdfplumber (table extraction)
- **Data Processing**: pandas
- **Excel Output**: openpyxl

## Notes

- The script is **universal** and works with any PDF following the same format
- No hardcoded column indices - all detection is dynamic
- Automatically handles Japanese characters (▲/△) for negative values
- Supports multiple PDFs in batch processing

## License

This project is for educational and automation purposes.

## Support

For issues or questions, please refer to the error messages in the console output.
