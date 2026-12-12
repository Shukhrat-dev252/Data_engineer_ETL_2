from datetime import datetime

import pandas as pd

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def transform(books):
    """Принимает список словарей (результат extract) и возвращает чистую таблицу."""
    df = pd.DataFrame(books)

    # 1. Убираем дубликаты (одна книга = один url)
    df = df.drop_duplicates(subset=["url"])

    # 2. Цена: "£51.77" -> 51.77
    df["price"] = pd.to_numeric(
        df["price"].str.extract(r"(\d+(?:\.\d+)?)")[0],
        errors="coerce",
    )

    # 3. Рейтинг: "Three" -> 3
    df["rating"] = df["rating"].map(RATING_MAP)

    # 4. Наличие: "In stock" -> True, иначе False
    df["in_stock"] = df["in_stock"].str.contains("In stock", case=False)

    # 5. Название: убираем пробелы по краям
    df["title"] = df["title"].str.strip()

    # 6. Время сбора данных
    df["scraped_at"] = datetime.now().replace(microsecond=0)

    # 7. Выбрасываем строки, где нет обязательных значений
    df = df.dropna(subset=["title", "price", "rating"])
    df["rating"] = df["rating"].astype(int)

    # 8. Порядок столбцов как в таблице MySQL
    df = df[["title", "price", "rating", "in_stock", "url", "page", "scraped_at"]]

    return df.reset_index(drop=True)


if __name__ == "__main__":
    from extract import extract_all

    raw = extract_all(max_pages=3)    # для проверки берём 3 страницы
    df = transform(raw)

    print(df.head())
    print("\nТипы данных:")
    print(df.dtypes)
    print("\nПропуски:")
    print(df.isna().sum())
    print("\nЦена:")
    print(df["price"].describe())
    print("\nСредняя цена по рейтингу:")
    print(df.groupby("rating")["price"].agg(["count", "mean"]).round(2))