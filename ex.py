try:
    result = 10 / 0
except ZeroDivisionError:
    print("Cannot divide by zero.")
    result = None
amount = 100
print(amount / 15)

divisor = 105
result = (10 / divisor) if divisor != 0 else None
print(result)

items = ["apple", "banana", "cherry"]
index = 9

try:
    print(items[index])
except IndexError:
    print("Index is out of range.")

if index < len(items):
    print(items[index])
else:
    print("Index is out of range.")