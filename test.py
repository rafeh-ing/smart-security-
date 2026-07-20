from payload_engine.filters.payload_filter import PayloadFilter

tests = [

    "' OR 1=1--",
    "<script>alert(1)</script>",
    "../../../../etc/passwd",

    "sudo apt install sqlmap",
    "mkdir test",
    "git clone repo",

    "${7*7}",
]

for t in tests:
    print(PayloadFilter.looks_like_payload(t), t)
