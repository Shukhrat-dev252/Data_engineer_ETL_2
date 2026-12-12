# Books ETL Pipeline

🇬🇧 English | [🇷🇺 Русский](README.ru.md)

An ETL pipeline that collects a book catalog from [books.toscrape.com](https://books.toscrape.com/), cleans the data and loads it into MySQL.

```
Selenium + BeautifulSoup   →   Pandas   →   MySQL
       (Extract)           (Transform)      (Load)
```

## What each stage does

| Stage | File | Tools | Description |
|---|---|---|---|
| Extract | `extract.py` | Selenium, BeautifulSoup | Selenium opens the catalog and walks through all 50 pages via the "Next" button. BeautifulSoup extracts title, price, rating, availability and URL from every book card. |
| Transform | `transforms.py` | Pandas | Converts `£51.77` to `51.77`, `Three` to `3`, `In stock` to `True`; removes duplicates and rows with missing required values; adds a `scraped_at` timestamp. |
| Load | `load.py` | SQLAlchemy, PyMySQL | Writes the data to MySQL with `INSERT ... ON DUPLICATE KEY UPDATE`, so the pipeline is **idempotent**: running it again updates existing rows instead of creating duplicates. |

`main.py` runs all three stages in order.

## Project structure

```
books_etl/
├── config.example.py   # settings template (copy to config.py)
├── config.py           # real settings (not committed)
├── extract.py          # Extract: Selenium + BeautifulSoup
├── transforms.py       # Transform: Pandas
├── load.py             # Load: MySQL
├── main.py             # runs the whole pipeline
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10+
- Google Chrome (Selenium downloads the matching driver automatically)
- MySQL 8

## Setup and run

1. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Create the database and table in MySQL:

   ```sql
   CREATE DATABASE IF NOT EXISTS books_db CHARACTER SET utf8mb4;
   USE books_db;

   CREATE TABLE IF NOT EXISTS books (
       id         INT AUTO_INCREMENT PRIMARY KEY,
       title      VARCHAR(255) NOT NULL,
       price      DECIMAL(6,2),
       rating     TINYINT,
       in_stock   BOOLEAN,
       url        VARCHAR(255) UNIQUE,
       page       INT,
       scraped_at DATETIME
   );
   ```

3. Copy `config.example.py` to `config.py` and set your MySQL password.

4. Run the pipeline:

   ```bash
   python main.py
   ```

   To test on a few pages only, change the last line of `main.py` to `run(max_pages=3)`.

## Design decisions

- **Extract does not clean data.** Raw values are stored as scraped; all cleaning happens in Transform. If a cleaning rule changes, the site does not need to be scraped again.
- **`url` is `UNIQUE`** and acts as the natural key of a book, which makes repeated runs safe.
- **`DECIMAL(6,2)` for price** avoids the rounding errors of `FLOAT`.
- **Explicit waits** (`WebDriverWait`, `staleness_of`) are used instead of `time.sleep`, so the scraper does not read a page before it has loaded or read the same page twice.
- **The browser is always closed** (`try / finally`), even if an error occurs.

## Example queries

```sql
-- number of books and average price by rating
SELECT rating, COUNT(*) AS books, ROUND(AVG(price), 2) AS avg_price
FROM books
GROUP BY rating
ORDER BY rating;

-- five most expensive books
SELECT title, price FROM books ORDER BY price DESC LIMIT 5;
```

## Results

- Books collected and loaded: **1000** (fill in after your run)
- Run time: **... sec** (fill in after your run)
- Re-running the pipeline keeps the row count at 1000

## Possible improvements

- Replace `print` with the `logging` module
- Add retries when a page fails to load
- Normalize the schema (separate `categories` table)
- Schedule daily runs and keep a price history

## Notes

The site books.toscrape.com is a sandbox created for practicing web scraping. When scraping real websites, check `robots.txt` and the terms of use, add delays between requests and do not collect personal data.

## Tech stack

Python · Selenium · BeautifulSoup · Pandas · SQLAlchemy · MySQL
