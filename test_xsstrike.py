from pathlib import Path

from payload_engine.parsers.xsstrike_parser import XSStrikeParser

parser = XSStrikeParser(
    Path("/home/rafeh/smart-security-dataset/payload_engine/raw/xsstrike")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
