"""
DBMS Enricher

Infers the target database engine from
the payload and source path.
"""

from .base_enricher import BaseEnricher


class DBMSEnricher(BaseEnricher):

    NAME = "dbms"

    DBMS_RULES = {

        "mysql": "MySQL",
        "mariadb": "MariaDB",
        "postgres": "PostgreSQL",
        "postgresql": "PostgreSQL",
        "pgsql": "PostgreSQL",
        "sqlite": "SQLite",
        "oracle": "Oracle",
        "mssql": "Microsoft SQL Server",
        "sql server": "Microsoft SQL Server",
        "sqlserver": "Microsoft SQL Server",
        "sybase": "Sybase",
        "db2": "IBM DB2",
        "informix": "Informix",
        "firebird": "Firebird",
        "h2": "H2",
        "hsqldb": "HSQLDB",
        "clickhouse": "ClickHouse",
        "cockroach": "CockroachDB",

        "mongodb": "MongoDB",
        "couchdb": "CouchDB",
        "redis": "Redis",
        "cassandra": "Cassandra",
        "elasticsearch": "Elasticsearch",
        "neo4j": "Neo4j",
    }

    def enrich(self, record):

        if record.get("dbms"):
            return record

        text = " ".join([
            str(record.get("payload", "")),
            str(record.get("source_file", "")),
        ]).lower()

        for keyword, dbms in self.DBMS_RULES.items():

            if keyword in text:

                record["dbms"] = dbms
                break

        return record
