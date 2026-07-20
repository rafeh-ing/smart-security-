from pathlib import Path

from payload_engine.parsers.seclists_parser import SecListsParser

parser = SecListsParser(
    Path("/home/rafeh/smart-security-dataset/tools/SecLists")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
