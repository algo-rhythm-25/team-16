# SecurePay

**Team 16:** SecurePay (payment platform)

## Team

See the [`members/`](members/) folder.

## Getting started

**On your laptop (VS Code):**

1. Clone this repo in VS Code: `Ctrl/Cmd + Shift + P` → **Git: Clone** → **Clone from GitHub**.
2. In the VS Code terminal, install the project's packages:

   ```
   uv sync
   ```

3. `Ctrl/Cmd + Shift + P` → **Python: Select Interpreter** → pick the `.venv` one.
4. Check it runs:

   ```
   uv run main.py
   ```

**In a Codespace:** on this page, **Code** → **Codespaces** → **Create codespace on main**.
Everything installs automatically. When it opens, run `uv run main.py` to check.

## Adding a package

```
uv add package-name
```

Then commit the changed `pyproject.toml` and `uv.lock`, so teammates get it with `uv sync`.

## How we work


# SecurePay — Suspicious Activity Monitor

**Team 16 | Algorithmic Thinking and Programming (ATP)**

**Problem Statement 3**

## 1. Project Overview

SecurePay is a Python-based suspicious activity monitoring
system that identifies unusual transactions and authentication
attempts in a simulated digital payment environment.

The application processes incoming events sequentially,
evaluates them against predefined security rules and
individual customer spending patterns, and ranks suspicious
events by severity for further review.

Rather than treating every suspicious transaction as fraudulent,
SecurePay distinguishes between anomaly detection and
transaction rejection.

## 2. Problem Statement

The objective is to design an algorithm that:

- Processes transactions and login attempts as a continuous stream.
- Identifies unusual activity relative to individual customer behaviour.
- Assigns severity levels to suspicious events.
- Prioritises alerts for efficient human review.
- Maintains computationally efficient customer and transaction records.

## 3. Key Features

- Dictionary-based customer profiles.
- Customer ID and password authentication.
- Transaction PIN verification.
- Maximum of three failed authentication attempts.
- Simulated phone number and QR-based payments.
- Transaction amount and recipient format validation.
- Personalised rolling transaction history.
- Income-based and balance-based anomaly detection.
- Severity-based alert prioritisation.
- Unique alert IDs and sequential event IDs.
- Transaction balance updates.
- Interactive command-line interface.

## 4. System Architecture

```mermaid
flowchart TD
    A[Incoming Event] --> B{Event Type}
    B -->|Login| C[Authentication]
    C --> D{Login Successful?}
    D -->|Yes| E[Customer Menu]
    D -->|No| F[Generate Login Alert]
    B -->|Authenticated Transaction| G[Input Validation]
    E --> G
    G --> H[Evaluate Transaction Rules]
    H --> I{Suspicious Amount?}
    I -->|Yes| J[Generate Amount Alert]
    I -->|No| K{Sufficient Balance?}
    J --> K
    K -->|No| L[Reject Transaction]
    K -->|Yes| M[PIN Verification]
    M --> N{PIN Verified?}
    N -->|No| O[Severity 5 Alert and Rejection]
    N -->|Yes| P[Execute Payment]
    P --> Q{Amount Unflagged?}
    Q -->|Yes| R[Update Behavioural History]
    Q -->|No| S[Retain Existing History]
    F --> T[Severity-Based Alert Queues]
    J --> T
    O --> T
    T --> U[Reviewer Menu]
```

Each monitored event is evaluated immediately without waiting
for future events or processing the entire stream as a batch.

## 5. Severity Classification

| Severity | Flagging Condition | Action |
|---|---|---|
| 0 | No applicable rule violated | Continue processing |
| 1 | Invalid customer ID | Flag and deny login attempt |
| 2 | Incorrect password | Flag and deny login attempt |
| 3 | Amount exceeds 25% of monthly income | Flag for review |
| 3 | Amount exceeds personalised behavioural threshold | Flag for review |
| 4 | Amount exceeds available bank balance | Flag and reject payment |
| 5 | Third incorrect PIN attempt | Flag and reject payment |

When multiple amount-based rules are violated, all applicable
reasons are recorded and the highest severity is assigned.

Severity-3 transactions may still be completed if sufficient
balance is available and the correct PIN is entered.

The severity hierarchy is a project-defined monitoring policy,
not an empirically validated banking fraud-risk scale.

## 6. Personalised Behavioural Detection

Each customer has an independent behavioural record containing:

- A FIFO queue of recent eligible transaction amounts.
- A running sum of the amounts in the queue.

The queue retains a maximum of 20 transactions.

### Rolling Average

The historical average is calculated as:

$$
\mu = \frac{S}{n}
$$

Where:

- S is the running sum of historical transaction amounts.
- n is the number of retained transactions.

The personalised threshold is:

$$
T = \max(3\mu, 500)
$$

A transaction amount is flagged when it exceeds T, provided
the customer has at least five eligible historical transactions.

### Example

| Parameter | Customer A | Customer B |
|---|---:|---:|
| Historical average | Rs. 300 | Rs. 3,000 |
| Personalised threshold | Rs. 900 | Rs. 9,000 |
| Incoming transaction | Rs. 2,000 | Rs. 2,000 |
| Behavioural flag | Yes | No |

The same transaction amount can produce different results
depending on the customer's historical spending behaviour.

### Updating the History

Only successfully completed, unflagged transactions are added
to the behavioural history.

When the queue reaches its maximum capacity:

1. Remove the oldest transaction.
2. Subtract its amount from the running sum.
3. Insert the new transaction.
4. Add its amount to the running sum.

The incoming transaction is evaluated before updating the
history, preventing it from influencing its own threshold.

## 7. Data Structures and Algorithmic Choices

### Customer Dictionary

Customer IDs are used as dictionary keys, enabling expected
constant-time customer lookup.

A dictionary is more suitable than a list because retrieving
a customer does not require sequentially searching all records.

### Singly Linked-List Queue

A custom FIFO queue is implemented using:

- Nodes containing a value and a next pointer.
- Front and rear pointers.
- A maintained size counter.

The queue supports constant-time insertion, removal,
front-element retrieval and size lookup.

It is reused for both behavioural history and alert management.

### Severity-Based Priority Queues

Suspicious alerts are stored in five FIFO queues, one for each
severity level.

The reviewer retrieves alerts by checking queues in descending
severity order:

```text
Severity 5 -> Highest priority
Severity 4
Severity 3
Severity 2
Severity 1 -> Lowest priority
```

Alerts with equal severity are retrieved in arrival order.

Since the number of severity levels is fixed at five, selecting
the highest-priority pending alert requires at most five checks.

### Comparison with Alternative Approaches

Let A represent the number of pending alerts.

| Approach | Insertion | Retrieve and remove highest priority |
|---|---:|---:|
| Unsorted list | O(1) amortised | O(A) |
| Sort list when review is requested | O(1) amortised | O(A log A) for a fresh sort |
| Binary heap | O(log A) | O(log A) |
| Five linked-list FIFO queues | O(1) | O(1) |

The fixed-severity queue approach was selected because the
application uses only five discrete priority levels.

A binary heap would be more suitable if the system required
a larger or continuously varying range of priority scores.

## 8. Complexity Analysis

Let:

- C = Number of customers
- K = Maximum transaction history size per customer
- A = Number of pending suspicious alerts

| Operation | Time Complexity |
|---|---:|
| Customer lookup | Expected O(1) |
| Queue insertion | O(1) |
| Queue removal | O(1) |
| Rolling average calculation | O(1) |
| Behavioural history update | Expected O(1) |
| Transaction rule evaluation | Expected O(1) |
| Authentication attempt evaluation | Expected O(1) |
| Alert insertion | O(1) |
| Highest-priority alert retrieval | O(1) |
| Display all pending alerts | O(A) |

These complexities assume bounded monetary values, credential
lengths and a fixed number of flagging rules.

Input format validation is linear in the length of the input.

### Space Complexity

- Customer profiles: O(C)
- Behavioural histories: O(CK)
- Pending alerts: O(A)

Overall space complexity:

$$
O(CK + A)
$$

Since the history size K is fixed at 20, this simplifies to:

$$
O(C + A)
$$

The application maintains bounded historical data per customer,
but the pending alert queue can grow if alerts are not reviewed.

## 9. Repository Structure

```text
team-16/
|
|-- main.py
|-- transactions.py
|-- customers.py
|-- authentication.py
|-- behaviour.py
|-- queue_ds.py
|-- alert_ds.py
|-- config.py
|-- events.py
|
|-- check_customers.py
|-- check_transactions.py
|-- test_authentication.py
|-- test_behaviour.py
|-- test_queue_ds.py
|-- alert_tests_ds.py
|
|-- members/
|-- notebooks/
|-- README.md
|-- pyproject.toml
|-- uv.lock
|-- .gitignore
```

### Module Responsibilities

| File | Responsibility |
|---|---|
| main.py | Application menus and module coordination |
| transactions.py | Transaction evaluation and execution |
| customers.py | Customer profiles and input validation |
| authentication.py | Login and PIN verification |
| behaviour.py | Personalised anomaly detection |
| queue_ds.py | Linked-list FIFO queue implementation |
| alert_ds.py | Alert creation, storage and prioritisation |
| config.py | Shared configuration parameters |
| events.py | Sequential event identification |

## 10. Installation and Execution

### Requirements

- Python 3.12 or later.
- No external Python libraries are required.

### Option A: GitHub Codespaces

1. Open the GitHub repository.
2. Select the main branch.
3. Click Code, then Codespaces.
4. Create or open a Codespace.
5. Open the terminal.

Run:

```bash
python main.py
```

Alternatively, using the course-provided uv environment:

```bash
uv sync
uv run main.py
```

### Option B: Run Locally

Clone the repository:

```bash
git clone https://github.com/algo-rhythm-25/team-16.git
cd team-16
```

Run the application:

```bash
python main.py
```

## 11. Using the Application

The main menu provides three options:

```text
----- MAIN MENU -----
1. Customer login
2. Review suspicious alerts
3. Exit
```

After successful authentication, a customer can:

- Make a simulated transaction.
- View their customer profile and available balance.
- Log out and return to the main menu.

The alert reviewer can:

- Display all pending alerts in descending severity order.
- Retrieve and remove the highest-priority pending alert.
- Inspect detailed evidence associated with an alert.

Fictional demonstration credentials are available in
`customers.py`.

## 12. Demonstrating Personalised Detection

Using customer C101 in a fresh application session:

1. Log in with the demonstration credentials.
2. Complete five transactions of Rs. 100, 200, 300, 400 and 500.
3. Attempt a transaction of Rs. 2,000.
4. Observe the severity-3 behavioural anomaly.
5. Complete the transaction using the correct PIN.
6. Log out and open the alert review menu.
7. Inspect the generated alert and its behavioural evidence.

Expected historical average: Rs. 300.

Expected personalised threshold: Rs. 900.

The flagged Rs. 2,000 transaction does not enter the
behavioural history.

**Important:** Perform all related transactions within the same
program session. Restarting the application resets its state.

## 13. Testing

The repository contains individual module tests and
demonstration scripts.

Run them from the repository root:

```bash
python check_customers.py
python check_transactions.py
python test_authentication.py
python test_behaviour.py
python test_queue_ds.py
python alert_tests_ds.py
```

The customer, transaction, authentication and behavioural
test files use assertions or unit tests.

The queue and alert demonstration scripts display their
results for manual verification.

### Edge Cases Considered

- Invalid customer IDs and passwords.
- Three consecutive authentication failures.
- PINs containing leading zeros.
- Invalid phone numbers and malformed UPI IDs.
- Zero, negative and nonnumeric transaction amounts.
- Amounts exactly equal to a threshold.
- Insufficient account balance.
- Insufficient behavioural history.
- Eviction of the oldest transaction from a full history.
- Independent customer histories.
- Multiple flagging rules triggered simultaneously.
- Equal-severity alert ordering.
- Empty alert queues.
- Balance preservation after rejected payments.

## 14. Team Contributions

| Member | Contribution |
|---|---|
| Member 1 | System integration, transaction engine, configuration, event identification and application controller |
| Member 2 | Linked-list queue implementation and severity-based alert management |
| Member 3 | Customer profiles, dictionary-based lookup and input validation |
| Member 4 | Login and transaction PIN authentication |
| Member 5 | Rolling transaction history and personalised behavioural detection |

All members contributed to module development, testing,
debugging and preparation of the final application.

## 15. Limitations and Future Improvements

SecurePay is an educational simulation, not a production
banking or fraud prevention system.

Current limitations include:

- Customer balances, behavioural histories and alerts are
  stored in memory and reset when the program terminates.
- Authentication credentials are fictional and stored in
  plaintext for demonstration purposes.
- Authentication limits apply to the current login session
  or transaction, rather than permanent account lockouts.
- Recipient validation checks format, not actual bank accounts.
- QR payments are simulated through UPI ID input.
- Payments simulate sender balance deductions only.
- Behavioural detection considers transaction amounts,
  not transaction frequency, location or device information.
- Detection thresholds are configurable heuristics.
- Alert review does not require separate reviewer authentication.
- Reviewed alerts are removed from the active queue without
  permanent archival.

Potential future improvements include persistent storage,
secure authentication, adaptive behavioural thresholds,
additional anomaly indicators and reviewer access controls.

## 16. Conclusion

SecurePay demonstrates how dictionaries, linked lists, FIFO
queues, incremental computation and severity-based prioritisation
can be combined to construct an efficient suspicious activity
monitoring system.

The project emphasises algorithmic efficiency, modular design,
personalised detection and sequential event processing rather
than visual interface complexity.
