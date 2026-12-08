class User:
    def __init__(self, name, city):
        self.name = name  # Saves 'name' onto this specific user
        self.city = city  # Saves 'city' onto this specific user

# Clean one-line creation:
u1 = User("Arun", "Chennai")
print(u1.name)  # Output: Arun
u2=User("Kishore","Chennai")
print(u2.name,u2.city)

class User2:
    pass

# Tedious manual setup for every single user:
u11 = User2()
u11.name = "Arun"
u11.city = "Chennai"

print(u11.name)  # Output: Arun
u22 = User2()
u22.name = "Kishore"
u22.city = "Chennai"
print(u22.name, u22.city)  # Output: Kishore Chennai