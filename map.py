import os
import pdfplumber
import pandas as pd
from datetime import datetime
import re

def extract_date_from_filename(filename):
    """Extract date from filename like centdaily20250930.pdf -> 2025-09-30"""
    match = re.search(r'(\d{8})', filename)
    if match:
        date_str = match.group(1)
        return datetime.strptime(date_str, '%Y%m%d').strftime('%Y-%m-%d')
    return None

def clean_value(cell_value):
    """Clean and format numerical value from table cell"""
    if not cell_value:
        return None

    cell_str = str(cell_value).strip()
    # Handle negative symbols ▲ and △
    is_negative = '▲' in cell_str or '△' in cell_str

    # Extract number
    match = re.search(r'(\d{1,3}(?:,\d{3})*)', cell_str)
    if match:
        number = match.group(1).replace(',', '')
        return f"-{number}" if is_negative else number

    return None

def extract_data_from_pdf(pdf_path):
    """Extract 財政 (Fiscal) data from the latest date column"""

    filename_date = extract_date_from_filename(os.path.basename(pdf_path))
    date = None
    fiscal_value = None

    try:
        with pdfplumber.open(pdf_path) as pdf:
            first_page = pdf.pages[0]
            tables = first_page.extract_tables()

            # Find the main table
            target_table = None
            for table in tables:
                if table and len(table) > 5:
                    first_cells = ' '.join([str(cell) if cell else '' for cell in table[0][:3]])
                    if '単位' in first_cells or '需給' in first_cells:
                        target_table = table
                        break

            if not target_table and tables:
                target_table = max(tables, key=len)

            if target_table:
                # Find the LATEST (rightmost) date column
                latest_date_col_idx = None

                for i, row in enumerate(target_table[:3]):
                    date_columns = []
                    for col_idx, cell in enumerate(row):
                        if cell:
                            date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', str(cell))
                            if date_match:
                                parsed_date = f"{date_match.group(1)}-{date_match.group(2).zfill(2)}-{date_match.group(3).zfill(2)}"
                                date_columns.append((col_idx, parsed_date))

                    if date_columns:
                        # Take the RIGHTMOST date column
                        latest_date_col_idx, date = max(date_columns, key=lambda x: x[0])
                        print(f"  Latest date column: {date} (index {latest_date_col_idx})")
                        break

                # Extract 財政 value from the latest date column
                if latest_date_col_idx is not None:
                    for row in target_table:
                        if not row or len(row) <= latest_date_col_idx:
                            continue

                        label = str(row[0]).strip() if row[0] else ''

                        if label == '財政':
                            fiscal_value = clean_value(row[latest_date_col_idx])
                            try:
                                print(f"  Found Fiscal: {fiscal_value}")
                            except UnicodeEncodeError:
                                print(f"  Found Fiscal: {fiscal_value}".encode('utf-8', errors='replace').decode('utf-8'))
                            break

                # Fallback to filename date if not found
                if not date:
                    date = filename_date

    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
        import traceback
        traceback.print_exc()

    return date, fiscal_value

def map_all_pdfs_to_excel(download_dir, output_file):
    """Process all PDFs and create Excel in the template format"""

    pdf_files = sorted([f for f in os.listdir(download_dir) if f.endswith('.pdf')])

    if not pdf_files:
        print(f"No PDF files found in {download_dir}")
        return

    print(f"Found {len(pdf_files)} PDF file(s)\n")

    # Collect data
    dates = []
    values = []

    for pdf_file in pdf_files:
        pdf_path = os.path.join(download_dir, pdf_file)
        print(f"Processing: {pdf_file}")

        date, value = extract_data_from_pdf(pdf_path)

        if date:
            dates.append(date)
            values.append(value if value else '')
            print(f"  Date: {date}, Value: {value}")
        else:
            print(f"  Could not extract data")

    # Create DataFrame with exact format matching template
    # Row 0: Empty | Code
    # Row 1: Empty | Description
    # Row 2+: Date | Value

    data = {
        'col1': ['', '', ''] + dates,  # Empty rows for header, then dates
        'col2': [
            'CTCABCE.CURACCBALANCEFORECAST.JPN.B',
            'Current account balance change estimates forecast',
            ''
        ] + values
    }

    df = pd.DataFrame(data)

    # Save to Excel without pandas headers
    df.to_excel(output_file, sheet_name='DATA', index=False, header=False)
    print(f"\n{'='*60}")
    print(f"Data saved to: {output_file}")
    print(f"{'='*60}")

    # Display summary
    print("\nExtracted Data:")
    print(df.to_string(index=False))

if __name__ == "__main__":
    # Set paths
    download_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
    output_file = os.path.join(download_dir, "CTCABCE_MAPPED_DATA.xlsx")

    if not os.path.exists(download_dir):
        print(f"Download directory not found: {download_dir}")
    else:
        map_all_pdfs_to_excel(download_dir, output_file)
