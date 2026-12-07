# Member 4 — Login and Transaction PIN Authentication

## Scope

Member 4 owns:

- `authentication.py`
- `tests/test_authentication.py`

The module provides two functions:

- `check_login(customer_id, password, failed_attempts)`
- `check_pin(customer_id, entered_pin, failed_attempts)`

It reuses `get_customer()` from `customers.py` and the shared constants in
`config.py`. It does not create alerts, modify balances, read transaction
history, collect terminal input, or manage menus.

## Return contract

Every call returns exactly these four keys:

| Key | Meaning |
|---|---|
| `status` | `SUCCESS`, `RETRY`, or `BLOCKED` |
| `failed_attempts` | Updated count supplied back to the caller |
| `severity` | Alert severity associated with this failed attempt |
| `reason` | Short explanation, or `None` on success |

## Login rules

- Invalid customer ID: severity 1 and one failed login attempt.
- Incorrect password: severity 2 and one failed login attempt.
- The counter is shared across invalid-ID and wrong-password failures
  within the same login session.
- The third failure returns `BLOCKED`.
- Correct credentials return `SUCCESS` and reset the counter to zero.

## PIN rules

- `check_pin()` assumes the customer has already authenticated.
- First and second incorrect PIN attempts return `RETRY`, severity 0.
- Third incorrect PIN attempt returns `BLOCKED`, severity 5.
- Correct PIN returns `SUCCESS` and resets the counter to zero.
- PINs are compared as strings so leading zeros are retained.

## Counter ownership and integration

The application controller (Member 1) owns the counters. It passes the
current count into each function and stores the returned count.

Example:

```python
failed_attempts = 0

result = check_login("C101", "wrong-password", failed_attempts)
failed_attempts = result["failed_attempts"]
```

For PIN attempts, Member 1 must initialize a separate counter for each
transaction. A new transaction starts with zero PIN failures.

Member 1 should create the severity-5 alert when `check_pin()` returns
`BLOCKED`. Member 4 must not create that alert directly.

## Testing

Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests use Python's standard-library `unittest`; no extra package is
required.

## Security limitation

The supplied customer profiles contain plaintext demonstration passwords
and PINs. This is acceptable only for the fictional classroom simulation.
A production payment system must not store credentials this way and would
need appropriate password hashing, secure PIN verification, protected
transport, rate limiting, and session controls.

## Suggested 90-second presentation

"Our responsibility was to implement SecurePay's login and transaction
PIN authentication. We created two functions, one for login and one for
transaction PIN verification. Each function handles one attempt and
returns a structured result containing status, updated failure count,
severity, and reason.

For login, an invalid customer ID produces severity 1, while an incorrect
password produces severity 2. Both count toward the same three-attempt
session limit. For transaction PINs, the first two incorrect attempts
allow a retry, while the third blocks the transaction with severity 5.

We kept the failure counters in the application controller rather than
using global variables. This makes the authentication module reusable
and easier to test. We also preserved PINs as strings so values such as
0428 and 0987 work correctly. Unit tests cover successful authentication,
invalid credentials, mixed failures, lockout, counter resets, and
leading-zero PINs."
