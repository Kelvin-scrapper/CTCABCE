import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import winreg
import os

# Configuration
HEADLESS = True  # Set to True to run browser in headless mode (no GUI)

def get_chrome_version():
    """Detect Chrome version from Windows registry"""
    try:
        # Try to get Chrome version from registry
        key_paths = [
            r"SOFTWARE\Google\Chrome\BLBeacon",
            r"SOFTWARE\Wow6432Node\Google\Chrome\BLBeacon"
        ]

        for key_path in key_paths:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path)
                version, _ = winreg.QueryValueEx(key, "version")
                winreg.CloseKey(key)
                print(f"Detected Chrome version: {version}")
                return version
            except:
                continue

        # If registry method fails, try alternative method
        import subprocess
        result = subprocess.run(
            ['reg', 'query', 'HKEY_CURRENT_USER\\Software\\Google\\Chrome\\BLBeacon', '/v', 'version'],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            version = result.stdout.split()[-1]
            print(f"Detected Chrome version: {version}")
            return version

    except Exception as e:
        print(f"Could not detect Chrome version: {e}")

    return None

def main():
    # Detect Chrome version first
    chrome_version = get_chrome_version()

    # Set up download directory
    download_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")
    if not os.path.exists(download_dir):
        os.makedirs(download_dir)
        print(f"Created download directory: {download_dir}")
    else:
        print(f"Using download directory: {download_dir}")

    # Initialize undetected Chrome driver
    options = uc.ChromeOptions()

    # Configure download settings
    prefs = {
        "download.default_directory": download_dir,
        "download.prompt_for_download": False,
        "download.directory_upgrade": True,
        "plugins.always_open_pdf_externally": True,  # Don't open PDF in browser, download it
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)

    # Headless mode configuration
    if HEADLESS:
        options.add_argument('--headless=new')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
    else:
        options.add_argument('--start-maximized')

    # Enable automatic translation
    options.add_argument('--lang=en')

    # Initialize driver with version detection
    if chrome_version:
        major_version = int(chrome_version.split('.')[0])
        print(f"Using Chrome major version: {major_version}")
        driver = uc.Chrome(options=options, version_main=major_version)
    else:
        print("Chrome version not detected, using default initialization...")
        driver = uc.Chrome(options=options, use_subprocess=True)

    try:
        # Navigate to the page
        url = "https://www.central-tanshi.com/market/short-termdaily.html"
        print(f"Navigating to {url}...")
        driver.get(url)

        # Wait for page to load
        print("Waiting for page to load...")
        time.sleep(5)

        # Translate the page to English using JavaScript
        print("Triggering translation...")
        driver.execute_script("""
            // Try to trigger Chrome's built-in translation
            var meta = document.createElement('meta');
            meta.httpEquiv = 'Content-Language';
            meta.content = 'en';
            document.head.appendChild(meta);

            // Mark page for translation
            document.documentElement.lang = 'ja';
        """)

        # Wait a moment for translation to potentially kick in
        time.sleep(3)

        print("Page loaded and translation attempted.")

        # Force right-click translate using JavaScript
        print("Forcing page translation...")
        driver.execute_script("""
            // Create and dispatch a context menu event to trigger translation
            var event = new MouseEvent('contextmenu', {
                bubbles: true,
                cancelable: true,
                view: window
            });
            document.body.dispatchEvent(event);
        """)
        time.sleep(2)

        # Find and click the "Past PDFs are here" link
        print("Looking for 'Past PDFs' link...")

        # Wait for the link to be clickable
        wait = WebDriverWait(driver, 15)

        # Try multiple strategies to find the link
        pdf_link = None

        try:
            # Strategy 1: Find by Japanese text
            print("Strategy 1: Searching by Japanese text...")
            pdf_link = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//a[contains(text(), '過去のpdfはこちら')]")
            ))
            print("Found 'Past PDFs' link by Japanese text!")
        except:
            try:
                # Strategy 2: Find by English translated text
                print("Strategy 2: Searching by translated text...")
                pdf_link = driver.find_element(By.XPATH,
                    "//a[contains(text(), 'Past PDFs') or contains(text(), 'past pdf')]")
                print("Found 'Past PDFs' link by translated text!")
            except:
                try:
                    # Strategy 3: Find by href pattern
                    print("Strategy 3: Searching by href pattern...")
                    pdf_link = driver.find_element(By.XPATH,
                        "//a[contains(@href, 'archive') or contains(@href, 'past') or contains(@href, 'pdf')]")
                    print("Found link by href pattern!")
                except:
                    print("Could not find specific 'Past PDFs' link.")
                    print("The page appears to already show PDF calendar.")

        # If we found a link, click it
        if pdf_link:
            # Scroll to the element
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", pdf_link)
            time.sleep(1)

            # Click the link
            print("Clicking on 'Past PDFs' link...")
            pdf_link.click()
            print("Successfully clicked the PDF link!")

            # Wait for new page to load
            time.sleep(5)

        # Now we are on the past PDFs page, look for 2023-2025 link
        print("\nLooking for '2023-2025' link...")
        try:
            link_2023_2025 = wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//a[contains(@href, 'dailypre20232025.html')]")
            ))
            print("Found '2023-2025' link!")

            # Scroll to and click the link
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", link_2023_2025)
            time.sleep(1)

            print("Clicking on '2023-2025' link...")
            link_2023_2025.click()
            print("Successfully clicked the '2023-2025' link!")

            # Wait for calendar page to load
            time.sleep(5)
        except Exception as e:
            print(f"Could not find or click '2023-2025' link: {e}")

        # Now find all PDF links in the calendar
        print("\nSearching for PDF links in calendar...")
        pdf_links = driver.find_elements(By.XPATH, "//a[contains(@href, '.pdf')]")

        print(f"\nFound {len(pdf_links)} PDF links!")

        # Get today's date
        from datetime import datetime
        today = datetime.now()
        current_date = today.strftime("%Y%m%d")

        print(f"\nSearching for PDF with current date: {current_date}")

        # Try to find link for current date or most recent date
        selected_link = None
        selected_date = None

        # Strategy: Look for current date, if not found, go backwards
        for days_back in range(10):  # Try up to 10 days back
            check_date = datetime.now()
            if days_back > 0:
                from datetime import timedelta
                check_date = check_date - timedelta(days=days_back)

            date_str = check_date.strftime("%Y%m%d")

            # Look for PDF with this date
            for link in pdf_links:
                href = link.get_attribute('href')
                if date_str in href:
                    selected_link = link
                    selected_date = check_date.strftime("%Y-%m-%d")
                    print(f"Found PDF for date: {selected_date}")
                    break

            if selected_link:
                break

        if selected_link:
            print(f"\nSelected PDF: {selected_link.get_attribute('href')}")

            # Scroll to the selected link
            driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", selected_link)
            time.sleep(1)

            # Highlight the selected link
            driver.execute_script("""
                arguments[0].style.border = '3px solid red';
                arguments[0].style.backgroundColor = 'yellow';
            """, selected_link)

            print(f"\nHighlighted the PDF for {selected_date}")
            print("Automatically downloading the PDF...")

            # Store the current window handle
            main_window = driver.current_window_handle

            # Automatically click to download
            selected_link.click()
            print("PDF link clicked!")
            time.sleep(3)

            # Check if a new window/tab was opened
            if len(driver.window_handles) > 1:
                print("New window detected, switching to it...")
                # Switch to the new window
                driver.switch_to.window(driver.window_handles[-1])
                print(f"Switched to new window: {driver.current_url}")

                # Wait for PDF viewer to load
                time.sleep(3)

                # Find and click the download button in the PDF viewer
                try:
                    print("Looking for download button in PDF viewer...")

                    # Try to find download button by different methods
                    download_clicked = False

                    # Method 1: Look for download button by aria-label or title
                    try:
                        download_btn = driver.find_element(By.XPATH,
                            "//button[@aria-label='Download' or @title='Download' or contains(@id, 'download')]")
                        download_btn.click()
                        print("Download button clicked!")
                        download_clicked = True
                    except:
                        pass

                    # Method 2: Use keyboard shortcut Ctrl+S
                    if not download_clicked:
                        print("Trying keyboard shortcut Ctrl+S...")
                        from selenium.webdriver.common.keys import Keys
                        from selenium.webdriver.common.action_chains import ActionChains

                        actions = ActionChains(driver)
                        actions.key_down(Keys.CONTROL).send_keys('s').key_up(Keys.CONTROL).perform()
                        print("Ctrl+S pressed to save PDF")
                        download_clicked = True

                    time.sleep(3)

                except Exception as e:
                    print(f"Could not click download button: {e}")
                    print("PDF should auto-download or you can manually download it")

                # Wait for download to start
                time.sleep(3)

                # Close the new window and switch back
                print("Closing PDF window and returning to main window...")
                driver.close()
                driver.switch_to.window(main_window)
                print("Returned to main window")
            else:
                print("PDF opened in same window!")
                time.sleep(3)
        else:
            print("\nNo PDF found for current date or recent dates.")
            print("\nFirst 10 available PDF links:")
            for i, link in enumerate(pdf_links[:10]):
                href = link.get_attribute('href')
                text = link.text
                print(f"{i+1}. {text} -> {href}")

        print(f"\nCurrent URL: {driver.current_url}")

        # Wait a moment to ensure download completes
        print("\nWaiting for download to complete...")
        time.sleep(5)

    except Exception as e:
        print(f"Error occurred: {str(e)}")
        import traceback
        traceback.print_exc()

    finally:
        driver.quit()
        print("Browser closed.")

if __name__ == "__main__":
    main()
