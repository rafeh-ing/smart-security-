"""
SQLMap Payload Parser

Extract payload knowledge from SQLMap XML files.
"""

from pathlib import Path

from .xml_parser import XMLParser
from .registry import register_parser


@register_parser
class SQLMapParser(XMLParser):

    SOURCE = "sqlmap"
    CATEGORY = "SQL Injection"

    SUPPORTED_EXTENSIONS = (
        ".xml",
    )


    def parse(self):

        files = self.scan_files()

        print(
            f"[SQLMap] Found {len(files)} XML files"
        )

        for xml_file in files:

            root = self.get_root(xml_file)

            if root is None:
                continue

            self.parse_tests(
                root,
                xml_file
            )


    # ------------------------------------------------


    def parse_tests(self, root, xml_file):

        tests = root.findall("test")

        for test in tests:

            title = self.text(
                test.find("title")
            )

            risk = self.text(
                test.find("risk")
            )

            level = self.text(
                test.find("level")
            )

            vector = self.text(
                test.find("vector")
            )

            clause = self.text(
                test.find("clause")
            )

            where = self.text(
                test.find("where")
            )


            dbms = self.extract_dbms(test)


            payloads = test.findall(
                ".//payload"
            )


            for payload_node in payloads:

                payload = self.text(
                    payload_node
                )


                if not payload:
                    continue


                self.create_record(

                    payload=payload,

                    source=self.SOURCE,

                    repository="SQLMap",

                    source_file=str(
                        xml_file.name
                    ),

                    category=self.CATEGORY,

                    subcategory=title,

                    technique=title,

                    dbms=dbms,

                    title=title,

                    risk=risk,

                    level=level,

                    vector=vector,

                    clause=clause,

                    where=where,

                    tags=[
                        "sqlmap",
                        "sql-injection"
                    ]

                )


    # ------------------------------------------------


    def extract_dbms(self, test):

        dbms = test.find(
            ".//dbms"
        )

        if dbms is None:
            return "generic"


        value = self.text(
            dbms
        )


        if not value:
            return "generic"


        return value.lower()
