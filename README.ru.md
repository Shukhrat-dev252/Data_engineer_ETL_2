# Books ETL Pipeline

[🇬🇧 English](README.md) | 🇷🇺 Русский

ETL-пайплайн: собирает каталог книг с [books.toscrape.com](https://books.toscrape.com/), очищает данные и загружает их в MySQL.

```
Selenium + BeautifulSoup   →   Pandas   →   MySQL
       (Extract)           (Transform)      (Load)
```

## Что делает каждый этап

| Этап | Файл | Инструменты | Описание |
|---|---|---|---|
| Extract | `extract.py` | Selenium, BeautifulSoup | Selenium открывает каталог и проходит все 50 страниц кнопкой «Next». BeautifulSoup достаёт из каждой карточки название, цену, рейтинг, наличие и ссылку. |
| Transform | `transforms.py` | Pandas | Превращает `£51.77` в `51.77`, `Three` в `3`, `In stock` в `True`; удаляет дубликаты и строки без обязательных значений; добавляет время сбора `scraped_at`. |
| Load | `load.py` | SQLAlchemy, PyMySQL | Записывает данные в MySQL через `INSERT ... ON DUPLICATE KEY UPDATE`, поэтому пайплайн **идемпотентен**: повторный запуск обновляет существующие строки и не создаёт дублей. |

`main.py` запускает все три этапа по порядку.

## Структура проекта

```
books_etl/
├── config.example.py   # шаблон настроек (скопировать в config.py)
├── config.py           # реальные настройки (не публикуется)
├── extract.py          # Extract: Selenium + BeautifulSoup
├── transforms.py       # Transform: Pandas
├── load.py             # Load: MySQL
├── main.py             # запуск всего пайплайна
├── requirements.txt
└── README.md
```

## Требования

- Python 3.10+
- Google Chrome (Selenium сам скачает нужный драйвер)
- MySQL 8

## Установка и запуск

1. Установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

2. Создайте базу данных и таблицу в MySQL:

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

3. Скопируйте `config.example.py` в `config.py` и укажите пароль от MySQL.

4. Запустите пайплайн:

   ```bash
   python main.py
   ```

   Чтобы проверить работу на нескольких страницах, измените последнюю строку `main.py` на `run(max_pages=3)`.

## Принятые решения

- **Extract не чистит данные.** Значения сохраняются как есть, вся очистка происходит в Transform. Если правило очистки изменится, сайт не нужно парсить заново.
- **`url` уникален (`UNIQUE`)** и служит естественным ключом книги, благодаря чему повторные запуски безопасны.
- **`DECIMAL(6,2)` для цены** исключает ошибки округления, свойственные `FLOAT`.
- **Явные ожидания** (`WebDriverWait`, `staleness_of`) вместо `time.sleep`: скрипт не читает страницу раньше, чем она загрузилась, и не читает одну и ту же страницу дважды.
- **Браузер закрывается всегда** (`try / finally`), даже при ошибке.

## Примеры запросов

```sql
-- количество книг и средняя цена по рейтингу
SELECT rating, COUNT(*) AS books, ROUND(AVG(price), 2) AS avg_price
FROM books
GROUP BY rating
ORDER BY rating;

-- пять самых дорогих книг
SELECT title, price FROM books ORDER BY price DESC LIMIT 5;
```

## Результаты

- Собрано и загружено книг: **1000** (впишите после своего запуска)
- Время работы: **... сек** (впишите после своего запуска)
- При повторном запуске число строк остаётся равным 1000

## Возможные улучшения

- Заменить `print` на модуль `logging`
- Добавить повторные попытки, если страница не загрузилась
- Нормализовать схему (отдельная таблица `categories`)
- Запускать по расписанию и копить историю цен

## Примечание

Сайт books.toscrape.com создан специально для тренировки парсинга. При работе с реальными сайтами проверяйте `robots.txt` и условия использования, делайте паузы между запросами и не собирайте персональные данные.

## Стек

Python · Selenium · BeautifulSoup · Pandas · SQLAlchemy · MySQL
