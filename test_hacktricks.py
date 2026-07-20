from pathlib import Path

from payload_engine.parsers.hacktricks_parser import HackTricksParser

parser = HackTricksParser(
    Path("payload_engine/raw/hacktricks")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
