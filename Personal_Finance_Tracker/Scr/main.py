import argparse


parser = argparse.ArgumentParser(
    description="Finance Tracker CLI Application"
)


parser.add_argument(
    "--name",
    type=str,
    help="Enter your name"
)

parser.add_argument(
    "--amount",
    type=float,
    help="Enter transaction amount"
)

parser.add_argument(
    "--category",
    type=str,
    help="Enter expense category"
)


args = parser.parse_args()


if args.name:
    print("User:", args.name)

if args.amount is not None:
    print("Amount:", args.amount)

if args.category:
    print("Category:", args.category)
