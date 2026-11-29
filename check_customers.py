
from customers import *

# TEST 1: Customer existence

print("TEST 1")
print(customer_exists("C101"))  # True
print(customer_exists("C999"))  # False


# TEST 2: Customer retrieval

print("\nTEST 2")
print(get_customer("C101"))
print(get_customer("C999"))


# TEST 3: Customer display

print("\nTEST 3")
display_customer("C101")


# TEST 4: Amount validation

print("\nTEST 4")
print(validate_amount("500"))       # 500
print(validate_amount("1000"))      # 1000
print(validate_amount("0"))         # None
print(validate_amount("-500"))      # None
print(validate_amount("500.50"))    # None
print(validate_amount("hello"))     # None


# TEST 5: Recipient validation

print("\nTEST 5")
print(validate_recipient("9876543210", "phone"))  # True
print(validate_recipient("987654321", "phone"))   # False

print(validate_recipient("aarav@hdfcbank", "QR")) # True
print(validate_recipient("", "QR"))               # False


# TEST 6: Leading zero PIN

print("\nTEST 6")
print(get_customer("C101")["pin"])  # 0428


