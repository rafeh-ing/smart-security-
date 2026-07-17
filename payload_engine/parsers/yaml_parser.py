"""
Generic YAML Parser
"""

from pathlib import Path
import yaml

from .base_parser import BaseParser


class YAMLParser(BaseParser):

    def load_yaml(self, file: Path):

        try:
            with open(file, "r", encoding="utf-8") as f:
                return yaml.safe_load(f)

        except Exception:

            return None

    def yaml_files(self):

        return sorted(
            list(self.root.rglob("*.yaml")) +
            list(self.root.rglob("*.yml"))
        )
