import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from clean import add_delivery_flags, one_review_per_order  # noqa: E402


def test_delivered_on_estimated_day_is_not_late():
    o = pd.DataFrame({
        "order_delivered_customer_date": pd.to_datetime(["2018-03-10 18:30", "2018-03-11 09:00"]),
        "order_estimated_delivery_date": pd.to_datetime(["2018-03-10", "2018-03-10"]),
        "order_delivered_carrier_date": pd.to_datetime(["2018-03-05", "2018-03-05"]),
        "shipping_limit_date": pd.to_datetime(["2018-03-06", "2018-03-04"]),
    })
    out = add_delivery_flags(o)
    assert out.late.tolist() == [False, True]
    assert out.dispatch_late.tolist() == [False, True]


def test_latest_review_kept():
    r = pd.DataFrame({"order_id": ["a", "a", "b"], "review_score": [1, 5, 3],
                      "review_answer_timestamp": pd.to_datetime(["2018-01-01", "2018-01-05", "2018-01-02"])})
    kept = one_review_per_order(r)
    assert kept.loc["a", "review_score"] == 5 and len(kept) == 2
