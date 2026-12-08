class Budget:
    def __init__(s, limit, spent):
        s.limit = limit
        s.spent = spent

    @property
    def remaining(s):
        return s.limit - s.spent
budget = Budget(5000, 3000)

print(budget.remaining)