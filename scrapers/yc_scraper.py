import time

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import MAX_RESULTS_PER_SOURCE
from scrapers.utils import create_driver, logger


def scrape_yc(role, location):
    base_url = "https://www.ycombinator.com/jobs/role"
    url = f"{base_url}/{role}/{location}" if location else f"{base_url}/{role}"

    driver = create_driver()
    wait = WebDriverWait(driver, 20)
    jobs_data = []

    try:
        logger.info("Starting YC scraper for role '%s' in '%s'", role, location)
        driver.get(url)

        wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "li.my-2"))
        )

        job_cards = driver.find_elements(By.CSS_SELECTOR, "li.my-2")[:MAX_RESULTS_PER_SOURCE]

        for index, card in enumerate(job_cards, start=1):
            try:
                company_name = ""
                spans = card.find_elements(By.CSS_SELECTOR, "span.font-bold")

                for span in spans:
                    text = span.text.strip()
                    if text:
                        company_name = text
                        break

                if "(" in company_name:
                    company_name = company_name.split("(")[0].strip()

                scraped_job_title = ""
                job_links = card.find_elements(
                    By.CSS_SELECTOR,
                    "a.text-sm.font-semibold"
                )

                for job_link in job_links:
                    text = job_link.text.strip()
                    if text:
                        scraped_job_title = text
                        break

                company_link = card.find_element(
                    By.XPATH,
                    ".//a[contains(@href, '/companies/')]"
                )

                driver.execute_script("arguments[0].scrollIntoView(true);", company_link)
                time.sleep(1)

                driver.execute_script("arguments[0].click();", company_link)
                driver.switch_to.window(driver.window_handles[-1])

                website = "Not found"
                try:
                    website_elem = wait.until(
                        EC.presence_of_element_located(
                            (By.CSS_SELECTOR, "div.inline-block.group-hover\\:underline")
                        )
                    )
                    website = website_elem.text.strip()
                except Exception:
                    logger.info("YC website not found for result %s", index)

                jobs_data.append({
                    "job_title": scraped_job_title,
                    "company_name": company_name,
                    "company_website": website
                })

                driver.close()
                driver.switch_to.window(driver.window_handles[0])
                time.sleep(1)

            except Exception as error:
                logger.warning("YC failed on result %s: %s", index, error)
                continue

    except Exception as error:
        logger.error("Y Combinator scraper error: %s", error)

    finally:
        driver.quit()

    return jobs_data
