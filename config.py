# config.py
# Shared configuration constants for SecurePay

# Behavioral baseline
history_size = 20
min_history = 5
anomaly_multiplier = 3
min_amount_threshold = 500

# Transaction rules
income_limit_percentage = 0.25

# Authentication
max_login_attempts = 3
max_pin_attempts = 3

# Severity levels
severity_normal = 0
severity_invalid_id = 1
severity_wrong_password = 2
severity_income_limit = 3
severity_unusual_amount = 3
severity_insufficient_balance = 4
severity_wrong_pin = 5