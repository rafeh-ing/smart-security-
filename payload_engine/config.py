from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

TOOLS = PROJECT_ROOT / "tools"

RAW = PROJECT_ROOT / "payload_engine" / "raw"

SOURCES = {

    "sqlmap": Path.home() / "tools" / "sqlmap",

    "payloadsallthethings": PROJECT_ROOT / "notebooks" / "PayloadsAllTheThings",

    "seclists": TOOLS / "SecLists",

    "hacktricks": RAW / "hacktricks",

    "commix": RAW / "commix",

    "dalfox": RAW / "dalfox",

    "xsstrike": RAW / "xsstrike",

    "ghauri": RAW / "ghauri",

    "payloadbox": RAW / "payloadbox",

    "owasp": RAW / "owasp_wstg",

    "nuclei": RAW / "nuclei",

    "nosqlmap": RAW / "nosqlmap",
}
