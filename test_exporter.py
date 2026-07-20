from pathlib import Path

from payload_engine.parsers.auto_loader import load_all_parsers
from payload_engine.dataset.builder import DatasetBuilder

load_all_parsers()

REPOSITORIES = {

    "sqlmap":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/sqlmap",

    "hacktricks":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/hacktricks",

    "nuclei":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/nuclei",

    "payloadsallthethings":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/payloadsallthethings",

    "seclists":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/SecLists",

    "xsstrike":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/xsstrike",

    "commix":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/commix",

    "nosqlmap":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/nosqlmap",

    "dalfox":
        "/home/rafeh/smart-security-dataset/payload_engine/raw/dalfox",
}

builder = DatasetBuilder(REPOSITORIES)

df = builder.build()

builder.export(
    Path("payload_engine/output")
)

print("\nExport completed.")
