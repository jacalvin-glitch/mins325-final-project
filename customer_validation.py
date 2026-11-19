import re

def valid_customer_id(value):
    return bool(re.fullmatch(r"CUS-\d{4}", value))

for value in ["CUS-1001", "CUS-ABC", "CUS-2222"]:
    print(value, valid_customer_id(value))