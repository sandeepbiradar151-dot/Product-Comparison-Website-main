from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils import analyze_reviews_with_bert, analyze_description

import time

def scrape_myntra(query):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920x1080")
    options.add_argument("user-agent=Mozilla/5.0")

    driver = webdriver.Chrome(options=options)
    url = f"https://www.myntra.com/{query.replace(' ', '%20')}"
    driver.get(url)

    results = []
    try:
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CLASS_NAME, "product-base"))
        )
        time.sleep(2)

        products = driver.find_elements(By.CLASS_NAME, "product-base")

        for product in products:
            try:
                name = product.find_element(By.CLASS_NAME, "product-product").text
                price = product.find_element(By.CLASS_NAME, "product-discountedPrice").text
                image = product.find_element(By.TAG_NAME, "img").get_attribute("src")

                # Reviews not available => fallback
                sentiment = analyze_description(name)

                results.append({
                    "name": name,
                    "price": price,
                    "image": image,
                    "site": "Myntra",
                    "verdict": sentiment["verdict"],
                    "summary": sentiment["summary"],
                    "stats": sentiment["stats"]
                })

                if len(results) >= 10:
                    break
            except Exception as inner_err:
                print("⚠️ Skipping a product due to error:", inner_err)
                continue

    except Exception as e:
        print("❌ Myntra scraping error:", e)
    finally:
        driver.quit()

    return results
