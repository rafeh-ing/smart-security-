"""
Parser Registry
"""

PARSER_REGISTRY = {}


def register_parser(cls):
    source = getattr(cls, "SOURCE", cls.__name__.lower())
    PARSER_REGISTRY[source] = cls
    return cls


def get_parser(source):
    return PARSER_REGISTRY.get(source)


def get_all_parsers():
    return PARSER_REGISTRY


def list_parsers():
    return sorted(PARSER_REGISTRY.keys())
