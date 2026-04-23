import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from config import MAX_RESULTS_PER_SOURCE
from scrapers.utils import create_driver, logger


def scrape_builtin(job_title, location):
    driver = create_driver()
    wait = WebDriverWait(driver, 20)
    jobs = []

    try:
        logger.info("Starting Built In scraper for '%s' in '%s'", job_title, location)
        driver.get("https://builtin.com")

        job_input = wait.until(
            EC.element_to_be_clickable((By.ID, "searchJobsInput"))
        )
        job_input.clear()
        job_input.send_keys(job_title)

        location_input = wait.until(
            EC.element_to_be_clickable((By.ID, "locationDropdownInput"))
        )

        location_input.click()
        location_input.send_keys(Keys.CONTROL, "a")
        location_input.send_keys(Keys.DELETE)
        time.sleep(1)

        for char in location:
            location_input.send_keys(char)
            time.sleep(0.3)

        first_location_div = wait.until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "ul.dropdown-menu div[id^='location-']")
            )
        )

        first_location_label = first_location_div.find_element(
            By.XPATH, "./ancestor::label"
        )

        driver.execute_script(
            "arguments[0].scrollIntoView({block:'center'});",
            first_location_label
        )
        time.sleep(0.5)
        first_location_label.click()

        search_button = wait.until(
            EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(., 'See Jobs')]")
            )
        )
        search_button.click()

        time.sleep(4)

        job_cards = driver.find_elements(
            By.CSS_SELECTOR, "div[data-id='job-card']"
        )[:MAX_RESULTS_PER_SOURCE]

        for index, card in enumerate(job_cards, start=1):
            try:
                scraped_job_title = card.find_element(
                    By.CSS_SELECTOR,
                    "a[data-id='job-card-title']"
                ).text.strip()

                company_link = card.find_element(
                    By.CSS_SELECTOR,
                    "a[data-id='company-title']"
                )
                company_name = company_link.text.strip()

                driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});",
                    company_link
                )
                time.sleep(0.5)

                driver.execute_script("arguments[0].click();", company_link)
                driver.switch_to.window(driver.window_handles[-1])

                website = "Not found"
                try:
                    website_link = wait.until(
                        EC.presence_of_element_located(
                            (By.XPATH, "//a[contains(text(),'View Website')]")
                        )
                    )
                    website = website_link.get_attribute("href")
                except Exception:
                    logger.info("Built In website not found for result %s", index)

                jobs.append({
                    "job_title": scraped_job_title,
                    "company_name": company_name,
                    "company_website": website
                })

                driver.close()
                driver.switch_to.window(driver.window_handles[0])

            except Exception as error:
                logger.warning("Built In failed on result %s: %s", index, error)
                continue

    except Exception as error:
        logger.error("Built In scraper error: %s", error)

    finally:
        driver.quit()

    return jobs