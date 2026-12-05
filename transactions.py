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