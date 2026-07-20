"""
Automatic parser loader
"""

def load_all_parsers():

    from .sqlmap_parser import SQLMapParser
    from .hacktricks_parser import HackTricksParser
    from .nuclei_parser import NucleiParser
    from .patt_parser import PATTParser
    from .seclists_parser import SecListsParser
    from .xsstrike_parser import XSStrikeParser
    from .commix_parser import CommixParser
    from .nosqlmap_parser import NoSQLMapParser
    from .dalfox_parser import DalfoxParser

    return True
