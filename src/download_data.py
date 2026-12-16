"""Download the Olist e-commerce tables from Olist's own GitHub repo.

Source: Olist, "Brazilian E-Commerce Public Dataset by Olist" (real, anonymised orders, 2016-2018),
published by Olist at https://github.com/olist/work-at-olist-data and on Kaggle under CC BY-NC-SA 4.0.

    python src/download_data.py   -> data/raw/*.csv
"""
from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
EXPECTED = {  # rows, to check the download is complete
    "olist_orders_dataset": 99441,
    "olist_order_items_dataset": 112650,
    "olist_order_reviews_dataset": 99224,
    "olist_customers_dataset": 99441,
    "olist_sellers_dataset": 3095,
}


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name, rows in EXPECTED.items():
        path = RAW / f"{name}.csv"
        if not path.exists():
            print("downloading", name)
            urlretrieve(BASE + f"{name}.csv", path)
        n = len(pd.read_csv(path))
        assert n == rows, f"{name}: expected {rows} rows, got {n}"
    print("all files present and complete")


if __name__ == "__main__":
    main()
