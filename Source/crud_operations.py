

from Source.database import SessionLocal
from Source.db_models import TransactionDB

from datetime import date


def create_transaction():

    session = SessionLocal()

    try:
        transaction = TransactionDB(
            category="Food",
            amount=500,
            description="Lunch",
            transaction_type="Expense",
            transaction_date=date(2023, 6, 1)
        )

        session.add(transaction)
        session.commit()

        print("Transaction added successfully!")
        print("Generated ID:", transaction.id)

    except Exception as e:
        session.rollback()
        print("Error:", e)

    finally:
        session.close()
# READ - Retrieve all transactions
def read_transactions():

    session = SessionLocal()

    try:
        transactions = session.query(TransactionDB).all()

        if not transactions:
            print("No transactions found.")
            return

        print("\nAll Transactions:")

        for transaction in transactions:
            print(
                f"ID: {transaction.id}, "
                f"Amount: {transaction.amount}, "
                f"Description: {transaction.description}, "
                f"Type: {transaction.transaction_type}"
            )

    except Exception as e:
        print("Error reading transactions:", e)

    finally:
        session.close()


# UPDATE - Modify an existing transaction
def update_transaction(transaction_id, new_amount, new_description):

    session = SessionLocal()

    try:
        transaction = session.query(TransactionDB).filter_by(
            id=transaction_id
        ).first()

        if transaction:
            transaction.amount = new_amount
            transaction.description = new_description

            session.commit()

            print("Transaction updated successfully!")

        else:
            print("Transaction not found.")

    except Exception as e:
        session.rollback()
        print("Error updating transaction:", e)

    finally:
        session.close()


# DELETE - Remove an existing transaction
def delete_transaction(transaction_id):

    session = SessionLocal()

    try:
        transaction = session.query(TransactionDB).filter_by(
            id=transaction_id
        ).first()

        if transaction:
            session.delete(transaction)
            session.commit()

            print("Transaction deleted successfully!")

        else:
            print("Transaction not found.")

    except Exception as e:
        session.rollback()
        print("Error deleting transaction:", e)

    finally:
        session.close()



if __name__ == "__main__":
     """read_transactions()"""
     """update_transaction(transaction_id=1, new_amount=600, new_description="Lunch with dessert")"""
     delete_transaction(transaction_id=3)