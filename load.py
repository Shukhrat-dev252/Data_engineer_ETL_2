from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from config import DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME


def get_engine():
    """Создаёт подключение к MySQL."""
    url = URL.create(
        drivername="mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        query={"charset": "utf8mb4"},
    )
    return create_engine(url)


INSERT_SQL = text("""
    INSERT INTO books (title, price, rating, in_stock, url, page, scraped_at)
    VALUES (:title, :price, :rating, :in_stock, :url, :page, :scraped_at)
    ON DUPLICATE KEY UPDATE
        title      = VALUES(title),
        price      = VALUES(price),
        rating     = VALUES(rating),
        in_stock   = VALUES(in_stock),
        page       = VALUES(page),
        scraped_at = VALUES(scraped_at)
""")


def load(df):
    """Записывает таблицу Pandas в MySQL (без дублей)."""
    df = df.copy()
    df["in_stock"] = df["in_stock"].astype(int)
    df["scraped_at"] = df["scraped_at"].dt.strftime("%Y-%m-%d %H:%M:%S")

    records = df.to_dict("records")
    engine = get_engine()

    with engine.begin() as conn:
        conn.execute(INSERT_SQL, records)
        total = conn.execute(text("SELECT COUNT(*) FROM books")).scalar()

    print(f"Отправлено строк: {len(records)}")
    print(f"Всего строк в таблице books: {total}")


if __name__ == "__main__":
    from extract import extract_all
    from transforms import transform

    raw = extract_all(max_pages=3)
    df = transform(raw)
    load(df)