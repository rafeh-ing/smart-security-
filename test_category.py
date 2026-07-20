from payload_engine.enrichers.category_enricher import CategoryEnricher

record = {
    "payload": "' OR 1=1--",
    "source_file": "PayloadsAllTheThings/SQL Injection/MySQL.md",
    "category": None,
}

enricher = CategoryEnricher()

print(enricher.enrich(record))
