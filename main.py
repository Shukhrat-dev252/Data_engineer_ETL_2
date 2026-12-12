import time

from extract import extract_all
from transforms import transform
from load import load


def run(max_pages=None):
    """Запускает весь ETL-пайплайн. max_pages=None -> все страницы."""
    start = time.time()

    print("=== EXTRACT ===")
    raw = extract_all(max_pages=max_pages)
    if not raw:
        raise RuntimeError("Extract ничего не собрал, загружать нечего.")
    print(f"Собрано сырых строк: {len(raw)}")

    print("\n=== TRANSFORM ===")
    df = transform(raw)
    print(f"После очистки: {len(df)} строк (отброшено: {len(raw) - len(df)})")

    print("\n=== LOAD ===")
    load(df)

    print(f"\nГотово за {time.time() - start:.1f} сек.")


if __name__ == "__main__":
    run()
