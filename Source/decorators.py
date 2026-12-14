
from functools import wraps
from inspect import signature
import time

from Source.exceptions import InvalidAmountError


""" Decorator 1: Validate transaction amount"""
def validate_amount(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        bound = signature(func).bind(*args, **kwargs)
        amount = bound.arguments.get("amount")

        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise InvalidAmountError("Amount must be a number")

        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero")

        return func(*args, **kwargs)

    return wrapper


"""Decorator 2: Measure execution time"""
def timer(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.perf_counter()

        result = func(*args, **kwargs)

        end = time.perf_counter()

        print(f"{func.__name__} took {end - start:.6f} seconds")

        return result

    return wrapper
