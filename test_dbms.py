from payload_engine.enrichers.dbms_enricher import DBMSEnricher

record = {
    "payload": "' UNION SELECT version()",
    "source_file": "PayloadsAllTheThings/SQL Injection/MySQL.md",
    "dbms": None,
}

enricher = DBMSEnricher()

print(enricher.enrich(record))
