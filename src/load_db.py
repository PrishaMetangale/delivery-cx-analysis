"""Load the clean tables into SQLite so the questions can be asked in SQL.

    python src/load_db.py   -> data/cx.db
"""
import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
CLEAN, DB = ROOT / "data" / "clean", ROOT / "data" / "cx.db"


def main() -> None:
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    o = pd.read_csv(CLEAN / "orders.csv")
    for c in ["late", "dispatch_late", "complaint", "delivered_ok", "dates_ok"]:
        o[c] = o[c].map({True: 1, False: 0, "True": 1, "False": 0})
    o.to_sql("orders", con, index=False)
    pd.read_csv(CLEAN / "order_sellers.csv").to_sql("order_sellers", con, index=False)
    con.execute("create index ix_o on orders(order_id)")
    con.execute("create index ix_os on order_sellers(order_id)")
    con.commit()
    print("orders", len(o))


if __name__ == "__main__":
    main()
