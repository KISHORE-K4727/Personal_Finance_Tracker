class TransactionManager:

    def __enter__(self):
        print("Starting transaction processing")
        return self

    def __exit__(self, exc_type, exc_value, traceback):

        if exc_type:
            print("Transaction failed!:", exc_value)
        else:
            print("Transaction completed successfully")

        return False
    