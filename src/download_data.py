from pathlib import Path
from urllib.request import urlretrieve

import pandas as pd

BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
EXPECTED = {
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
