import os
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests
from urllib.parse import urlparse
import tempfile
import uuid

def setup_driver():
    options = Options()
    options.headless = False
    #options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-infobars")
    options.add_argument("--mute-audio")

    service = Service()
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def download_image_from_imx(link, zielordner):
    try:
        driver = setup_driver()
        driver.get(link)

        # Schritt 1: Formular-Button "Continue to your image..." klicken
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//input[@type='submit' and contains(@value, 'Continue')]"))
            )
            submit_button = driver.find_element(By.XPATH, "//input[@type='submit' and contains(@value, 'Continue')]")
            if submit_button.is_displayed():
                submit_button.click()
                print("✅ Formularbutton geklickt.")
                time.sleep(2)
            else:
                print("⚠️ Formularbutton ist nicht sichtbar.")
        except Exception as e:
            print(f"⚠️ Kein Submit-Button gefunden: {e}")

        # Schritt 2: Tab-Wechsel bei Weiterleitung
        if len(driver.window_handles) > 1:
            original_tab = driver.current_window_handle
            for handle in driver.window_handles:
                driver.switch_to.window(handle)
                if "imx.to" in driver.current_url:
                    print("🔁 Tabwechsel zu IMX-Zielseite.")
                    break
            else:
                print("⚠️ Kein gültiger IMX-Tab gefunden.")
                driver.quit()
                return None
            driver.switch_to.window(original_tab)
            driver.close()
            driver.switch_to.window(driver.window_handles[0])

        # Schritt 3: Bild finden
        WebDriverWait(driver, 6).until(
            EC.presence_of_element_located((By.TAG_NAME, "img"))
        )

        image_elements = driver.find_elements(By.TAG_NAME, "img")
        for img in image_elements:
            src = img.get_attribute("src")
            if not src:
                continue

            if (
                (src.endswith(".jpg") or src.endswith(".png"))
                and "imx.to" in src
                and "/css/" not in src
                and "/logo" not in src
                and img.size["width"] > 800
            ):
                print(f"✅ IMX Bild gefunden: {src}")
                r = requests.get(src, stream=True)
                if r.status_code == 200:
                    os.makedirs(zielordner, exist_ok=True)
                    ext = os.path.splitext(urlparse(src).path)[1]
                    filename = f"{uuid.uuid4().hex}{ext}"
                    pfad = os.path.join(zielordner, filename)
                    with open(pfad, 'wb') as f:
                        for chunk in r.iter_content(1024):
                            f.write(chunk)

                    if os.path.getsize(pfad) < 30 * 1024:
                        print(f"⛔ Datei zu klein: {filename} – wird gelöscht.")
                        os.remove(pfad)
                        return None

                    return pfad
        return None

    except Exception as e:
        print(f"❌ Fehler in IMX-Verarbeitung: {e}")
        return None
    finally:
        driver.quit()






def download_image_from_pixhost(link, zielordner):
    try:
        driver = setup_driver()
        driver.get(link)

        # Warte auf das erste "Continue to your image"
        try:
            btn1 = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(),'Continue to your image')]"))
            )
            btn1.click()
            print("✅ 'Continue to your image' geklickt.")
            time.sleep(1)
        except Exception:
            print("⚠️ Kein erster 'Continue to your image'-Button gefunden.")

        # Wechsel auf neuen Tab, falls einer geöffnet wurde
        if len(driver.window_handles) > 1:
            spam_tab = driver.current_window_handle
            for handle in driver.window_handles:
                driver.switch_to.window(handle)
                if "pixhost" in driver.current_url:
                    print("🔁 Neuer Tab erkannt – wechsle dorthin.")
                    break
            else:
                print("⚠️ Kein gültiger Pixhost-Tab gefunden.")
                driver.quit()
                return None
            driver.switch_to.window(spam_tab)
            driver.close()
            driver.switch_to.window(driver.window_handles[0])

        # Warte auf das zweite "Continue to your image"
        try:
            btn2 = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(),'Continue to your image')]"))
            )
            btn2.click()
            print("✅ 'Continue to your image' geklickt.")
            time.sleep(1)
        except Exception:
            print("⚠️ Kein zweiter 'Continue to your image'-Button gefunden.")

        # Warte auf Bildanzeige
        WebDriverWait(driver, 6).until(
            EC.presence_of_element_located((By.ID, "image"))
        )

        image_element = driver.find_element(By.ID, "image")
        image_url = image_element.get_attribute("src")
        print(f"✅ Bildquelle gefunden: {image_url}")

        if image_url:
            r = requests.get(image_url, stream=True)
            if r.status_code == 200:
                os.makedirs(zielordner, exist_ok=True)
                ext = os.path.splitext(urlparse(image_url).path)[1]
                if not ext:
                    ext = ".jpg"
                filename = f"{uuid.uuid4().hex}{ext}"
                pfad = os.path.join(zielordner, filename)
                with open(pfad, 'wb') as f:
                    for chunk in r.iter_content(1024):
                        f.write(chunk)
                return pfad
            else:
                print("❌ Bild konnte nicht heruntergeladen werden.")
        return None

    except Exception as e:
        print(f"❌ Fehler in Pixhost-Verarbeitung: {e}")
        return None
    finally:
        driver.quit()
