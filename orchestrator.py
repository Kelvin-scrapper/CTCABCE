"""
Orchestrator Script for CTCABCE PDF Scraper and Data Mapper
This script automates the entire workflow:
1. Downloads PDFs from the website
2. Maps the data to Excel format
"""

import os
import sys
import time
from datetime import datetime

def run_pdf_scraper():
    """Run the main.py script to download PDFs"""
    print("\n" + "="*70)
    print("STEP 1: DOWNLOADING PDFs FROM WEBSITE")
    print("="*70 + "\n")

    try:
        import main
        main.main()
        print("\n✓ PDF download completed successfully!")
        return True
    except Exception as e:
        print(f"\n✗ Error during PDF download: {e}")
        return False

def run_data_mapper():
    """Run the map.py script to extract and map data"""
    print("\n" + "="*70)
    print("STEP 2: MAPPING PDF DATA TO EXCEL")
    print("="*70 + "\n")

    try:
        import map as map_module
        download_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
        output_file = os.path.join(download_dir, f"CTCABCE_MAPPED_DATA_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx")

        map_module.map_all_pdfs_to_excel(download_dir, output_file)
        print("\n✓ Data mapping completed successfully!")
        return True
    except Exception as e:
        print(f"\n✗ Error during data mapping: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main orchestrator function"""
    print("\n" + "="*70)
    print("CTCABCE PDF SCRAPER AND DATA MAPPER - ORCHESTRATOR")
    print("="*70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

    start_time = time.time()

    # Step 1: Download PDFs
    scraper_success = run_pdf_scraper()

    if not scraper_success:
        print("\n" + "="*70)
        print("⚠ WARNING: PDF download failed. Proceeding with existing PDFs...")
        print("="*70)

    # Wait a bit before mapping
    time.sleep(2)

    # Step 2: Map data from PDFs
    mapper_success = run_data_mapper()

    # Summary
    elapsed_time = time.time() - start_time
    print("\n" + "="*70)
    print("EXECUTION SUMMARY")
    print("="*70)
    print(f"PDF Download:  {'✓ SUCCESS' if scraper_success else '✗ FAILED'}")
    print(f"Data Mapping:  {'✓ SUCCESS' if mapper_success else '✗ FAILED'}")
    print(f"Total Time:    {elapsed_time:.2f} seconds")
    print(f"Completed at:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

    if scraper_success and mapper_success:
        print("✓ All operations completed successfully!")
        return 0
    else:
        print("⚠ Some operations failed. Please check the logs above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
