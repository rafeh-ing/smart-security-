from payload_engine.enrichers.enrichment_pipeline import EnrichmentPipeline

record = {

    "payload": "' UNION SELECT version()",

    "source_file": "PayloadsAllTheThings/SQL Injection/MySQL.md",

    "category": None,

    "dbms": None,

}

pipeline = EnrichmentPipeline()

print(

    pipeline.enrich(record)

)
