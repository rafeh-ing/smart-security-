from pathlib import Path

from payload_engine.parsers.ghauri_parser import GhauriParser

parser = GhauriParser(
    Path("/home/rafeh/smart-security-dataset/payload_engine/raw/ghauri")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
