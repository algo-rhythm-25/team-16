
from queue_ds import Queue

q = Queue()

import uuid
from datetime import datetime

alert_queues = {sev: Queue() for sev in range(1, 6)}

sensitive_keys = {"password", "pin"}

def _clean_details(details):
    cleaned = {}
    for key, value in details.items():
        if key.lower() not in sensitive_keys:
            cleaned[key] = value
    return cleaned

def create_alert(event_id, customer_id, severity, reasons, event_type, details):
    if severity not in alert_queues:
        raise ValueError("severity must be 1-5")
    return {
        "alert_id": str(uuid.uuid4()),
        "timestamp": datetime.now().isoformat(),
        "event_id": event_id,
        "customer_id": customer_id,
        "severity": severity,
        "reasons": list(reasons),
        "event_type": event_type,
        "details": _clean_details(details),}

def add_alert(alert):
    alert_queues[alert["severity"]].enqueue(alert)

def get_next_alert():
    for sev in range(5, 0, -1):
        if alert_queues[sev].size() > 0:
            return alert_queues[sev].dequeue()
    return None

def display_all_alerts():
    for sev in range(5, 0, -1):
        print(f"--- Severity {sev} ---")
        for alert in alert_queues[sev]:
            print(alert["alert_id"], alert["timestamp"],
                  alert["customer_id"], alert["reasons"])