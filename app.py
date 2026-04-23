from concurrent.futures import ThreadPoolExecutor
from flask import Flask, render_template, request

from scrapers.linkedin_scraper import scrape_linkedin
from scrapers.builtin_scraper import scrape_builtin
from scrapers.yc_scraper import scrape_yc

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():
    job_title = request.form.get("job_title", "").strip()
    location = request.form.get("location", "").strip()
    yc_role = request.form.get("yc_role", "").strip()
    yc_location = request.form.get("yc_location", "").strip()

    with ThreadPoolExecutor(max_workers=3) as executor:
        linkedin_future = executor.submit(scrape_linkedin, job_title, location)
        builtin_future = executor.submit(scrape_builtin, job_title, location)
        yc_future = executor.submit(scrape_yc, yc_role, yc_location)

        linkedin_jobs = linkedin_future.result()
        builtin_jobs = builtin_future.result()
        yc_jobs = yc_future.result()

    return render_template(
        "results.html",
        linkedin_jobs=linkedin_jobs,
        builtin_jobs=builtin_jobs,
        yc_jobs=yc_jobs,
        job_title=job_title,
        location=location,
        yc_role=yc_role,
        yc_location=yc_location,
    )


if __name__ == "__main__":
    app.run(debug=True)
