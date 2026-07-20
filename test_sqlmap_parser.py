from pathlib import Path

from payload_engine.parsers.sqlmap_parser import SQLMapParser


sqlmap_path = Path(
    "/home/rafeh/tools/sqlmap"
)


parser = SQLMapParser(
    sqlmap_path
)


parser.parse()


df = parser.dataframe()


print(df.head())

print()
print("Total payloads:", len(df))
