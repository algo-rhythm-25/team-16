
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

    severity_labels = {
        5: "CRITICAL",
        4: "HIGH",
        3: "ELEVATED",
        2: "MODERATE",
        1: "LOW"
    }

    total = 0

    for severity in alert_queues:
        total += alert_queues[severity].size()

    print("\n" + "=" * 50)
    print("    SECUREPAY | SUSPICIOUS ACTIVITY REPORT")
    print("=" * 50)

    print("Total pending alerts:", total)

    if total == 0:
        print("No suspicious alerts pending review.")
        return

    for severity in range(5, 0, -1):

        if alert_queues[severity].is_empty():
            continue

        print("\n" + "-" * 50)
        print("SEVERITY", severity, "-", severity_labels[severity])
        print("-" * 50)

        for alert in alert_queues[severity]:

            print("\nCustomer ID:", alert["customer_id"])
            print("Event type:", alert["event_type"])
            print("Event ID:", alert["event_id"])

            details = alert["details"]

            if "amount" in details:
                print("Amount: Rs.", details["amount"])

            behaviour = details.get("behaviour")

            if behaviour is not None:

                if behaviour["threshold"] is not None:
                    print("Historical average: Rs.", behaviour["average"])
                    print("Personal threshold: Rs.", behaviour["threshold"])

            print("Reasons:")

            for reason in alert["reasons"]:
                print(" -", reason)

            print("-" * 50)

    print("\nEnd of report.")