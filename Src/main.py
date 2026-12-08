
import argparse


def main():

    parser = argparse.ArgumentParser(
        description="Finance Tracker - Manage your income and expenses"
    )

    parser.add_argument(
        "--add",
        action="store_true",
        help="Add a new income or expense transaction"
    )

    
    parser.add_argument(
        "--view",
        action="store_true",
        help="View all transactions"
    )

    
    parser.add_argument(
        "--summary",
        action="store_true",
        help="View income, expenses and balance summary"
    )

    
    args = parser.parse_args()

    
    if args.add:
        print("\n[ADD TRANSACTION]")
        print("Add Transaction feature selected.")
        print("Transaction functionality will be implemented soon.")

    elif args.view:
        print("\n[VIEW TRANSACTIONS]")
        print("View Transactions feature selected.")
        print("Transaction display functionality will be implemented soon.")

    elif args.summary:
        print("\n[FINANCIAL SUMMARY]")
        print("Financial Summary feature selected.")
        print("Summary calculation will be implemented soon.")

    else:
        parser.print_help()


# Application entry point
if __name__ == "__main__":
    main()
