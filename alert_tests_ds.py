
details= {"ip_address": "192.168.1.50","location": "Bangalore","device": "Android Phone","password": "mypassword123"}
alert =create_alert(event_id="EVT001",customer_id="CUST1001",severity=4,reasons=["Large transaction", "Unusual location"],event_type="transaction",details= {"ip_address": "192.168.1.50","location": "Bangalore","device": "Android Phone","password": "mypassword123"})
add_alert(alert)
#get_next_alert()
display_all_alerts()
print("
Next alert:")
print(get_next_alert())

print("
After removing one alert:")
display_all_alerts()