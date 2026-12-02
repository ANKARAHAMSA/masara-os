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
        "projects": values[(6, "projects")],
        "trend": trend,
        # Labelled demonstration rows until the Phase 3 projects module exists.
        "project_list": [
            dict(name="Atlas Studio rollout", client="Atlas Studio (sample)",
                 progress=76, status="On track", due="2026-07-12"),
            dict(name="Northline document AI", client="Northline (sample)",
                 progress=54, status="In progress", due="2026-07-20"),
            dict(name="Forma Labs discovery", client="Forma Labs (sample)",
                 progress=92, status="On track", due="2026-06-28"),
        ],
    }
