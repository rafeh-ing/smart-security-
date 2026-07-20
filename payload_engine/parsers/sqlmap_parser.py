"""
SQLMap Parser
"""

from pathlib import Path
import xml.etree.ElementTree as ET

from .base_parser import BaseParser
from .registry import register_parser


@register_parser
class SQLMapParser(BaseParser):

    SOURCE = "sqlmap"

    # ---------------------------------------------------------

    def discover_files(self):

        return sorted(
            self.root_directory.rglob("*.xml")
        )

    # ---------------------------------------------------------

    def parse(self):

        files = self.discover_files()

        print(
            f"[{self.SOURCE}] Found {len(files)} XML files"
        )

        for file in files:
            self.parse_file(file)

    # ---------------------------------------------------------

    def parse_file(self, file: Path):

        try:

            tree = ET.parse(file)

            root = tree.getroot()

        except Exception:

            return

        for test in root.iter():

            title = test.findtext("title")

            vector = test.findtext("vector")

            clause = test.findtext("clause")

            where = test.findtext("where")

            risk = test.findtext("risk")

            level = test.findtext("level")

            payload = vector

            if not payload:
                continue

            payload = self.normalize_text(payload)

            self.create_record(

                payload=payload,

                source=self.SOURCE,

                source_file=str(file),

                title=title,

                vector=vector,

                clause=clause,

                where=where,

                risk=risk,

                level=level,
            )
