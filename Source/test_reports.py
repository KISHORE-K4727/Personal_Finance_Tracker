from Source.database import SessionLocal
from Source.reports import category_summary, plot_category_summary

session = SessionLocal()

try:
    summary = category_summary(
        session,
        2026,
        11
    )

    print("\nMonthly Spending Summary")

    for item in summary:
        print(
            f"{item['category']}: "
            f"Total ₹ {item['total_spend']:,.2f} | "
            f"Avg ₹ {item['avg_spend']:,.2f}"
        )

    plot_category_summary(summary)

finally:
    session.close()