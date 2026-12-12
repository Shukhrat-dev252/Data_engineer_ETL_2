from urllib.parse import urljoin

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import START_URL


def make_driver(headless=True):
    """Запускает Chrome. headless=True -> без окна."""
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")
    return webdriver.Chrome(options=options)


def parse_books(html, page_url, page_number):
    """Разбирает HTML одной страницы и возвращает список книг."""
    soup = BeautifulSoup(html, "html.parser")
    books = []

    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        books.append({
            "title":    link["title"],
            "price":    card.select_one("p.price_color").get_text(strip=True),
            "rating":   card.select_one("p.star-rating")["class"][1],
            "in_stock": card.select_one("p.availability").get_text(strip=True),
            "url":      urljoin(page_url, link["href"]),
            "page":     page_number,
        })

    return books


def extract_all(max_pages=None, headless=True):
    """Проходит по страницам каталога и собирает все книги.
    max_pages=None -> до последней страницы."""
    driver = make_driver(headless)
    all_books = []

    try:
        driver.get(START_URL)
        page = 1

        while True:
            # ждём, пока на странице появятся карточки книг
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "article.product_pod"))
            )

            # Selenium отдаёт HTML, BeautifulSoup его разбирает
            books = parse_books(driver.page_source, driver.current_url, page)
            all_books.extend(books)
            print(f"Страница {page}: {len(books)} книг")

            if max_pages and page >= max_pages:
                break

            # есть ли кнопка Next?
            next_buttons = driver.find_elements(By.CSS_SELECTOR, "li.next > a")
            if not next_buttons:
                print("Последняя страница.")
                break

            # кликаем и ждём, пока старая страница исчезнет
            old_card = driver.find_element(By.CSS_SELECTOR, "article.product_pod")
            next_buttons[0].click()
            WebDriverWait(driver, 10).until(EC.staleness_of(old_card))
            page += 1
    finally:
        driver.quit()

    return all_books


if __name__ == "__main__":
    books = extract_all(max_pages=3)    # для проверки берём только 3 страницы

    print("Всего книг:", len(books))
    print("Уникальных ссылок:", len({b["url"] for b in books}))
    print(books[-1])