from transactions import (
    check_income_limit,
    check_balance,
    evaluate_transaction
)

#test 1: income based flagging

assert check_income_limit(15000, 40000) == True
assert check_income_limit(5000, 40000) == False
assert check_income_limit(10000, 40000) == False
assert check_income_limit(10001, 40000) == True

print("TEST 1: Passed")

#test 2: balance based flagging

assert check_balance(30000, 25000) == True
assert check_balance(5000, 25000) == False
assert check_balance(25000, 25000) == False
assert check_balance(25001, 25000) == True
assert check_balance(1, 0) == True

print("TEST 2: Passed")

#test 3: normal transaction

result = evaluate_transaction("C101", 5000)

assert result["severity"] == 0
assert result["reasons"] == []

print("TEST 3: Passed")

#test 4: income limit violation

result = evaluate_transaction("C101", 15000)

assert result["severity"] == 3
assert len(result["reasons"]) == 1
assert "Amount exceeds income-based limit" in result["reasons"]

print("TEST 4: Passed")

#test 5: multiple rule violations

result = evaluate_transaction("C101", 30000)

assert result["severity"] == 4
assert len(result["reasons"]) == 2
assert "Amount exceeds income-based limit" in result["reasons"]
assert "Insufficient bank balance" in result["reasons"]

print("TEST 5: Passed")

#test 6: only balance rule violated

result = evaluate_transaction("C108", 100001)

result = evaluate_transaction("C103", 13000)

assert result["severity"] == 4

print("TEST 6: Passed")

#test 7: invalid customer ID
assert evaluate_transaction("C999", 5000) is None

print("TEST 7: Passed")

#test 8: evaluation must not modify balance
from customers import get_customer

original_balance = get_customer("C101")["balance"]

evaluate_transaction("C101", 5000)

assert get_customer("C101")["balance"] == original_balance

print("TEST 8: Passed")

print("\nAll transaction tests passed.")