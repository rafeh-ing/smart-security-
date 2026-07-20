from pathlib import Path

from payload_engine.parsers.dalfox_parser import DalfoxParser

parser = DalfoxParser(
    Path("/home/rafeh/smart-security-dataset/payload_engine/raw/dalfox")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
