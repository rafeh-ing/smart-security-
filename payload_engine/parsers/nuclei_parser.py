"""
Nuclei Parser
"""

from .yaml_parser import YAMLParser
from .registry import register_parser


@register_parser
class NucleiParser(YAMLParser):

    SOURCE = "nuclei"

    def discover_files(self):

        files = list(self.root_directory.rglob("*.yaml"))
        files += list(self.root_directory.rglob("*.yml"))

        files = [
            f for f in files
            if ".git" not in str(f)
            and ".github" not in str(f)
        ]

        print(f"[Nuclei] Found {len(files)} YAML files")

        return files
