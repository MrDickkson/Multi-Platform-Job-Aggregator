# Multi-Platform Job Finder

A Flask-based job search application that scrapes live job listings from LinkedIn, Built In, and Y Combinator.

## Features

- Search LinkedIn jobs by title and location
- Search Built In jobs by title and location
- Search Y Combinator jobs by role and location
- Display job title, company name, and company website
- Responsive Bootstrap UI
- Parallel scraping for faster results

## Tech Stack

- Python
- Flask
- Selenium
- Bootstrap 5

## Installation

1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies

```bash
pip install -r requirements.txt
```

## Optional Chrome Profile Setup

If scraping works better with your local Chrome profile, set these environment variables:

```bash
CHROME_USER_DATA_DIR=your_chrome_user_data_dir
CHROME_PROFILE_DIRECTORY=your_profile_name
```

Optional headless mode:

```bash
HEADLESS=true
```

## Run the App

```bash
python app.py
```

Then open:

```bash
http://127.0.0.1:5000
```

## Notes

- This project uses Selenium, so response time depends on live browser automation.
- Website selectors may stop working if LinkedIn, Built In, or Y Combinator change their HTML structure.
- This project is intended for educational and portfolio purposes.