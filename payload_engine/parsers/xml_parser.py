"""
Generic XML Parser

Provides helper methods for XML-based payload repositories.

Inherited by:
    - SQLMapParser
    - GhauriParser
"""

from pathlib import Path
import xml.etree.ElementTree as ET

from .base_parser import BaseParser


class XMLParser(BaseParser):

    def load_xml(self, xml_file: Path):
        """
        Safely load an XML document.
        Returns None if parsing fails.
        """

        try:
            return ET.parse(xml_file)

        except Exception as e:
            print(f"[XML ERROR] {xml_file}: {e}")
            return None

    # -----------------------------------------------------

    def get_root(self, xml_file: Path):

        tree = self.load_xml(xml_file)

        if tree is None:
            return None

        return tree.getroot()

    # -----------------------------------------------------

    def find_all(self, root, xpath):

        if root is None:
            return []

        return root.findall(xpath)

    # -----------------------------------------------------

    def text(self, node, default=""):

        if node is None:
            return default

        if node.text is None:
            return default

        return node.text.strip()

    # -----------------------------------------------------

    def attributes(self, node):

        if node is None:
            return {}

        return node.attrib
