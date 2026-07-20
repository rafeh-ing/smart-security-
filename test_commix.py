from pathlib import Path

from payload_engine.parsers.commix_parser import CommixParser

parser = CommixParser(
    Path("/home/rafeh/smart-security-dataset/payload_engine/raw/commix")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
