from transactions import check_income_limit, check_balance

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

print("\nAll transaction tests passed.")