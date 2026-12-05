from customers import (
    customer_exists,
    get_customer,
    display_customer,
    validate_amount,
    validate_recipient
)


# TEST 1: Customer existence

assert customer_exists("C101") == True
assert customer_exists("C110") == True
assert customer_exists("C999") == False
assert customer_exists("") == False

print("TEST 1: Passed")


# TEST 2: Customer retrieval

customer = get_customer("C101")

assert customer is not None
assert customer["name"] == "Aarav Sharma"
assert customer["balance"] == 25000
assert customer["income"] == 40000
assert get_customer("C999") is None

print("TEST 2: Passed")


# TEST 3: Customer display

print("\nTEST 3: Customer display")

display_customer("C101")
display_customer("C999")

print("TEST 3: Manually verify displayed details")


# TEST 4: Amount validation

assert validate_amount("500") == 500
assert validate_amount("1000") == 1000
assert validate_amount(" 500 ") == 500
assert validate_amount("1") == 1

assert validate_amount("0") is None
assert validate_amount("-500") is None
assert validate_amount("500.50") is None
assert validate_amount("hello") is None
assert validate_amount("") is None
assert validate_amount("   ") is None
assert validate_amount("²") is None

print("TEST 4: Passed")


# TEST 5: Recipient validation

# Valid phone numbers
assert validate_recipient("9876543210", "phone") == True
assert validate_recipient("9876543210", "PHONE") == True
assert validate_recipient("9876543210", " phone ") == True

# Invalid phone numbers
assert validate_recipient("987654321", "phone") == False
assert validate_recipient("98765432101", "phone") == False
assert validate_recipient("98765abcde", "phone") == False
assert validate_recipient("", "phone") == False
assert validate_recipient("１２３４５６７８９０", "phone") == False

# Valid UPI IDs
assert validate_recipient("aarav@hdfcbank", "QR") == True

# Invalid UPI IDs
assert validate_recipient("", "QR") == False
assert validate_recipient("aarav@", "QR") == False
assert validate_recipient("@hdfcbank", "QR") == False
assert validate_recipient("a@b@c", "QR") == False
assert validate_recipient("aaravhdfcbank", "QR") == False
assert validate_recipient("aarav sharma@bank", "QR") == False
assert validate_recipient("aarav\tsharma@bank", "QR") == False

# Invalid payment method
assert validate_recipient("9876543210", "cash") == False

print("TEST 5: Passed")


# TEST 6: Leading zeros

assert get_customer("C101")["pin"] == "0428"
assert get_customer("C110")["pin"] == "0987"
assert get_customer("C110")["account_number"] == "0123456789"

print("TEST 6: Passed")


print("\nAll automated customer tests passed.")


