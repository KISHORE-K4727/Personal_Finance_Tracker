from Source.budget import check_budget
from Source.exceptions import BudgetExceededError


# Test Case 1: Budget exceeded
try:
    check_budget(2500, 2000)

except BudgetExceededError as e:
    print(e)


# Test Case 2: Budget exceeded
try:
    check_budget(15000, 2000)

except BudgetExceededError as e:
    print(e)


# Test Case 3: Within budget
try:
    check_budget(15000, 2000)

except BudgetExceededError as e:
    print(e)