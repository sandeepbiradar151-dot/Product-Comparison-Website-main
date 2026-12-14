from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils import analyze_reviews_with_bert, analyze_description
import time

def scrape_tata_cliq(query):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    url = f"https://www.tatacliq.com/search/?searchCategory=all&text={query.replace(' ', '%20')}"
    driver.get(url)

    results = []

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "ProductModule"))
        )
        time.sleep(2)
        items = driver.find_elements(By.CLASS_NAME, "ProductModule")

        for item in items:
            try:
                name = item.find_element(By.CLASS_NAME, "ProductDescription__Name").text.strip()
                price = item.find_element(By.CLASS_NAME, "ProductDescription__Price").text.strip()
                image = item.find_element(By.TAG_NAME, "img").get_attribute("src")

                sentiment = analyze_description(name)

                results.append({
                    "name": name,
                    "price": price,
                    "image": image,
                    "site": "Tata CLiQ",
                    "verdict": sentiment["verdict"],
                    "summary": sentiment["summary"],
                    "stats": sentiment["stats"]
                })

                if len(results) >= 10:
                    break
            except Exception as inner:
                print("⚠️ Skipping item due to:", inner)
                continue

    except Exception as e:
        print("❌ Tata CLiQ scraping error:", e)
    finally:
        driver.quit()

    return results
