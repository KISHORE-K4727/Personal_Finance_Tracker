from Source.models import Budget, Category

def test_budget_is_over_budget():
    food = Category.create_food_category()
    
    under_budget = Budget(food, limit_amount=1000, spent_amount=800)
    exact_budget = Budget(food, limit_amount=1000, spent_amount=1000)
    over_budget = Budget(food, limit_amount=1000, spent_amount=1200)

    assert under_budget.is_over_budget() is False
    assert exact_budget.is_over_budget() is False
    assert over_budget.is_over_budget() is True
