from payload_engine.classifiers.attack_classifier import AttackClassifier

clf = AttackClassifier()

tests = [

    "' OR 1=1--",

    "' UNION SELECT version()",

    "<script>alert(1)</script>",

    "../../../../etc/passwd",

    "${7*7}",

    "$(id)",

    "curl http://evil",

    "$where",

    "<!DOCTYPE foo [<!ENTITY xxe SYSTEM>",

]

for p in tests:

    print(f"{p:40} -> {clf.classify(p)}")
