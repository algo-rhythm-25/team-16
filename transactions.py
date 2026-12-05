from config import (
    income_limit_percentage,
    severity_normal,
    severity_income_limit,
    severity_insufficient_balance
)

from customers import get_customer

#true => rule violated
#false => rule not violated

def check_income_limit(amount, income):
    limit = income_limit_percentage * income

    if amount > limit:
        return True
    else:
        return False

def check_balance(amount, balance):

    if amount > balance:
        return True
    else:
        return False

def evaluate_transaction(customer_id, amount):

    customer = get_customer(customer_id)

    if customer is None:
        return None

    income = customer["income"]
    balance = customer["balance"]
    severity = severity_normal
    reasons = []

    if check_income_limit(amount, income):
        severity = max(severity, severity_income_limit)
        reasons.append("Amount exceeds income-based limit")

    if check_balance(amount, balance):

        severity = max(severity, severity_insufficient_balance)
        reasons.append("Insufficient bank balance")

    return {
        "customer_id": customer_id,
        "amount": amount,
        "severity": severity,
        "reasons": reasons,
        "income_limit": income_limit_percentage * income,
        "balance": balance
    }

# Complete a transaction after successful authentication

def execute_transaction(customer_id, amount, pin_verified):

    customer = get_customer(customer_id)

    if customer is None:
        return {
            "status": "FAILED",
            "reason": "Invalid customer ID"
        }

    # Ensure the amount is valid

    if type(amount) != int or amount <= 0:
        return {
            "status": "FAILED",
            "reason": "Invalid transaction amount"
        }

    # Check available balance

    if check_balance(amount, customer["balance"]):
        return {
            "status": "FAILED",
            "reason": "Insufficient bank balance"
        }

    # Check authentication result

    if not pin_verified:
        return {
            "status": "FAILED",
            "reason": "PIN verification failed"
        }

    # Store balance before completing transaction

    previous_balance = customer["balance"]

    # Complete transaction

    customer["balance"] -= amount

    return {
        "status": "SUCCESS",
        "customer_id": customer_id,
        "amount": amount,
        "previous_balance": previous_balance,
        "remaining_balance": customer["balance"]
    }