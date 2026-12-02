from decimal import Decimal
from sqlalchemy import select
from .schema import demo

MONTHS = ["January", "February", "March", "April", "May", "June"]


def snapshot(db):
    values = {
        (m, k): n
        for m, k, n in db.execute(select(demo.c.month, demo.c.metric, demo.c.units))
    }

    def money(month, key):
        fils = values[(month, key)]
        return f"{fils // 100}.{fils % 100:02d}"

    trend = [
        {
            "month": label[:3],
            "revenue": money(i, "revenue"),
            "expenses": money(i, "expenses"),
        }
        for i, label in enumerate(MONTHS, 1)
    ]
    profit = values[(6, "revenue")] - values[(6, "expenses")]
    return {
        "demo": True,
        "period": "June 2026",
        "revenue": money(6, "revenue"),
        "expenses": money(6, "expenses"),
        "profit": format(Decimal(profit).scaleb(-2), ".2f"),
        "outstanding": money(6, "outstanding"),
        "trend": trend,
    }
