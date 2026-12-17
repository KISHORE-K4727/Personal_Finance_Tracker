from Source.exceptions import BudgetExceededError

RED = "\033[91m"
GREEN = "\033[92m"
RESET = "\033[0m"


def check_budget(spent, budget_limit):

    if spent > budget_limit:
        print(
            f"{RED}OVER BUDGET! "
            f"Spent: ₹{spent}, "
            f"Budget: ₹{budget_limit}{RESET}"
        )

        raise BudgetExceededError(
            "Monthly budget exceeded!"
        )

    else:
        print(
            f"{GREEN}Within Budget! "
            f"Spent: ₹{spent}, "
            f"Budget: ₹{budget_limit}{RESET}"
        )

    return True