from pathlib import Path

from payload_engine.parsers.patt_parser import PATTParser

root = Path(
    "/home/rafeh/smart-security-dataset/notebooks/PayloadsAllTheThings"
)

parser = PATTParser(root)

parser.parse()

df = parser.dataframe()

print(df.shape)

print(df.head())
