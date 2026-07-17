"""
Automatically imports every parser inside payload_engine.parsers.
"""

import importlib
import pkgutil

import payload_engine.parsers as parsers_pkg


def load_all_parsers():
    """
    Import every *_parser.py file so decorators execute
    and parsers register automatically.
    """

    for _, module_name, _ in pkgutil.iter_modules(parsers_pkg.__path__):

        if not module_name.endswith("_parser"):
            continue

        if module_name in {
            "base_parser",
            "repository_parser",
            "xml_parser",
            "yaml_parser",
            "text_parser",
            "markdown_parser",
            "source_parser",
        }:
            continue

        importlib.import_module(
            f"payload_engine.parsers.{module_name}"
        )
