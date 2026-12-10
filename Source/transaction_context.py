from contextlib import contextmanager


@contextmanager
def transaction_context():

    print("Starting transaction")

    try:
        yield

    except Exception as e:
        print("Transaction failed:", e)
        raise

    finally:
        print("Transaction processing finished")