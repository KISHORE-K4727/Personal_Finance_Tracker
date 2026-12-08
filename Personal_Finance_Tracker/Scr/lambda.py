
transactions = [500, 200, 1000, 300]

sorted_transactions = sorted(
    transactions,
    key=lambda amount: amount
)

print(sorted_transactions)