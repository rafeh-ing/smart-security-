from pathlib import Path

from payload_engine.parsers.nosqlmap_parser import NoSQLMapParser

parser = NoSQLMapParser(
    Path("/home/rafeh/smart-security-dataset/payload_engine/raw/nosqlmap")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
