name = "KISHORE"
print(name)
categories =input("FOOD, ENTERTAINMENT, TRANSPORTATION, UTILITIES, OTHERS: ")
transactions = {
    "id":1,
    "categories":"Food",
    "amount": 200.0
}
ic=input("If Income Enter 'YES' else 'NO").strip().lower()
is_income = (ic=="yes")
amount = transactions["amount"]

if is_income:
    print("Type: Income (+₹" + str(amount) + ")")
else:
    print("Type: Expense (-₹" + str(amount) + ")")

