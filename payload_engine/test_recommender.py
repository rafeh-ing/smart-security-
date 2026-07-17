from recommender import recommend_payloads

test_alert = {
    "category": "SQL Injection",
    "param_location": "query",
    "method": "GET",
}

for r in recommend_payloads(test_alert):
    print(r)
