from transactions import (
    check_income_limit,
    check_balance,
    evaluate_transaction,
    execute_transaction
)

from customers import get_customer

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

# TEST 9: Successful transaction

customer = get_customer("C101")
original_balance = customer["balance"]

result = execute_transaction("C101", 5000, True)

assert result["status"] == "SUCCESS"
assert result["previous_balance"] == original_balance
assert result["remaining_balance"] == original_balance - 5000
assert customer["balance"] == original_balance - 5000

# Restore balance for subsequent tests

customer["balance"] = original_balance

print("TEST 9: Passed")


# TEST 10: Insufficient balance

result = execute_transaction("C101", 30000, True)

assert result["status"] == "FAILED"
assert result["reason"] == "Insufficient bank balance"
assert customer["balance"] == original_balance

print("TEST 10: Passed")


# TEST 11: Incorrect PIN

result = execute_transaction("C101", 5000, False)

assert result["status"] == "FAILED"
assert result["reason"] == "PIN verification failed"
assert customer["balance"] == original_balance

print("TEST 11: Passed")


# TEST 12: Transaction equal to available balance

result = execute_transaction("C101", original_balance, True)

assert result["status"] == "SUCCESS"
assert customer["balance"] == 0

customer["balance"] = original_balance

print("TEST 12: Passed")


# TEST 13: Invalid customer ID

result = execute_transaction("C999", 5000, True)

assert result["status"] == "FAILED"
assert result["reason"] == "Invalid customer ID"

print("TEST 13: Passed")


# TEST 14: Invalid transaction amounts

assert execute_transaction("C101", 0, True)["status"] == "FAILED"
assert execute_transaction("C101", -500, True)["status"] == "FAILED"
assert execute_transaction("C101", 500.50, True)["status"] == "FAILED"
assert execute_transaction("C101", "500", True)["status"] == "FAILED"

assert customer["balance"] == original_balance

print("TEST 14: Passed")


# TEST 15: Flagged but permissible transaction

evaluation = evaluate_transaction("C101", 15000)

assert evaluation["severity"] == 3

result = execute_transaction("C101", 15000, True)

assert result["status"] == "SUCCESS"
assert customer["balance"] == original_balance - 15000

customer["balance"] = original_balance

print("TEST 15: Passed")

def evaluate_transaction(customer_id, amount, behaviour_result=None):

    customer = get_customer(customer_id)

    if customer is None:
        return None

    income = customer["income"]
    balance = customer["balance"]

    severity = severity_normal
    reasons = []

    # Rule 1: Income-based limit

    if check_income_limit(amount, income):

        severity = max(severity, severity_income_limit)
        reasons.append("Amount exceeds income-based limit")

    # Rule 2: Personalised behavioural limit

    if behaviour_result is not None:

        if behaviour_result["flagged"]:

            severity = max(severity, severity_unusual_amount)
            reasons.append("Unusual transaction amount")

    # Rule 3: Available bank balance

    if check_balance(amount, balance):

        severity = max(severity, severity_insufficient_balance)
        reasons.append("Insufficient bank balance")

    return {
        "customer_id": customer_id,
        "amount": amount,
        "severity": severity,
        "reasons": reasons,
        "income_limit": income_limit_percentage * income,
        "balance": balance,
        "behaviour": behaviour_result
    }

print("\nAll transaction tests passed.")