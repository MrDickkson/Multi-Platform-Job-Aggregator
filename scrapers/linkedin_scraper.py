import random
import time
from urllib.parse import unquote, urlparse, parse_qs

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import MAX_RESULTS_PER_SOURCE
from scrapers.utils import create_driver, logger


def scrape_linkedin(job_title, location):
    driver = create_driver()
    wait = WebDriverWait(driver, 15)
    jobs_data = []

    try:
        logger.info("Starting LinkedIn scraper for '%s' in '%s'", job_title, location)
        driver.get("https://www.linkedin.com")
        time.sleep(random.uniform(3, 5))

        try:
            find_job_btn = wait.until(
                EC.element_to_be_clickable((By.LINK_TEXT, "Find a new job"))
            )
            find_job_btn.click()
        except Exception:
            logger.info("LinkedIn 'Find a new job' button not clicked; continuing")

        job_field = wait.until(
            EC.presence_of_element_located((By.ID, "job-search-bar-keywords"))
        )
        job_field.clear()
        job_field.send_keys(job_title)
        job_field.send_keys(Keys.ENTER)

        loc_field = wait.until(
            EC.presence_of_element_located((By.ID, "job-search-bar-location"))
        )
        loc_field.clear()
        loc_field.send_keys(location)
        loc_field.send_keys(Keys.ENTER)

        time.sleep(4)

        job_cards = wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "a.base-card__full-link")
            )
        )[:MAX_RESULTS_PER_SOURCE]

        for index, card in enumerate(job_cards, start=1):
            try:
                card.click()
                time.sleep(3)

                scraped_job_title = wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "h2.top-card-layout__title")
                    )
                ).text.strip()

                company_elem = wait.until(
                    EC.presence_of_element_located(
                        (By.CSS_SELECTOR, "a.topcard__org-name-link")
                    )
                )
                company_name = company_elem.text.strip()

                company_elem.click()
                time.sleep(3)

                if len(driver.window_handles) > 1:
                    driver.switch_to.window(driver.window_handles[-1])

                website = "Not found"
                try:
                    about_div = wait.until(
                        EC.visibility_of_element_located(
                            (By.CSS_SELECTOR, "div[data-test-id='about-us__website']")
                        )
                    )

                    website_elem = about_div.find_element(
                        By.CSS_SELECTOR,
                        "a[data-tracking-control-name='about_website']"
                    )

                    raw_href = website_elem.get_attribute("href")
                    parsed_url = urlparse(raw_href)
                    query_string = parse_qs(parsed_url.query)
                    website = unquote(query_string.get("url", ["Not found"])[0])

                except Exception:
                    logger.info("LinkedIn website not found for result %s", index)

                jobs_data.append({
                    "job_title": scraped_job_title,
                    "company_name": company_name,
                    "company_website": website
                })

                if len(driver.window_handles) > 1:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[0])

                driver.back()
                time.sleep(2)

            except Exception as error:
                logger.warning("LinkedIn failed on result %s: %s", index, error)
                continue

    except Exception as error:
        logger.error("LinkedIn scraper error: %s", error)

    finally:
        driver.quit()

    return jobs_data