from pathlib import Path

from payload_engine.parsers.nuclei_parser import NucleiParser

parser = NucleiParser(
    Path("payload_engine/raw/nuclei")
)

parser.parse()

df = parser.dataframe()

print(df.shape)
print(df.head())
