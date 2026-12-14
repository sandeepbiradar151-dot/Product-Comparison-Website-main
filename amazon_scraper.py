from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from utils import analyze_reviews_with_bert, analyze_description
import time

def scroll_down(driver):
    for _ in range(3):
        driver.execute_script("window.scrollBy(0, document.body.scrollHeight);")
        time.sleep(2)

def scrape_amazon(query):
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0")

    driver = webdriver.Chrome(options=options)
    url = f"https://www.amazon.in/s?k={query.replace(' ', '+')}"
    driver.get(url)

    results = []

    try:
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "div.s-main-slot"))
        )

        scroll_down(driver)

        items = driver.find_elements(By.CSS_SELECTOR, "div.s-main-slot > div[data-component-type='s-search-result']")
        for item in items:
            try:
                title = item.find_element(By.CSS_SELECTOR, "h2 span").text.strip()
                image = item.find_element(By.TAG_NAME, "img").get_attribute("src")
                try:
                    price_el = item.find_element(By.CSS_SELECTOR, "span.a-price-whole")
                    price = "₹" + price_el.text.strip()
                except:
                    price = "₹N/A"

                # Visit product page to scrape real reviews
                product_link = item.find_element(By.CSS_SELECTOR, "a.a-link-normal.s-no-outline").get_attribute("href")
                driver.execute_script("window.open(arguments[0]);", product_link)
                driver.switch_to.window(driver.window_handles[1])
                time.sleep(2)

                review_elements = driver.find_elements(By.CSS_SELECTOR, ".review-text-content span")
                reviews = [r.text.strip() for r in review_elements if r.text.strip()]
                driver.close()
                driver.switch_to.window(driver.window_handles[0])

                # Sentiment Analysis
                sentiment = analyze_reviews_with_bert(reviews, title) if reviews else analyze_description(title)

                results.append({
                    "name": title,
                    "price": price,
                    "image": image,
                    "site": "Amazon",
                    "verdict": sentiment["verdict"],
                    "summary": sentiment["summary"],
                    "stats": sentiment["stats"]
                })

                if len(results) >= 10:
                    break

            except Exception as inner_error:
                print("⚠️ Skipping product due to error:", inner_error)
                continue

    except Exception as e:
        print("❌ Amazon scraping error:", e)
    finally:
        driver.quit()

    return results
