"""
Payload Filter

Removes obvious non-payloads while keeping offensive payloads.
"""

import re


class PayloadFilter:

    MIN_LENGTH = 2
    MAX_LENGTH = 500

    # ---------------------------------------------------------

    BLACKLIST_PREFIXES = (

        "#",
        "//",

        "sudo ",
        "apt ",
        "apt-get ",
        "yum ",
        "dnf ",
        "pacman ",

        "cd ",
        "ls ",
        "pwd ",
        "mkdir ",
        "rmdir ",
        "cp ",
        "mv ",
        "rm ",

        "git ",
        "docker ",
        "kubectl ",
        "helm ",

        "python ",
        "python3 ",
        "pip ",
        "pip3 ",

        "curl ",
        "wget ",

        "echo ",
        "cat ",
        "chmod ",
        "chown ",

        "systemctl ",
        "service ",

        "export ",
        "set ",

        "nano ",
        "vim ",
        "vi ",
    )

    # ---------------------------------------------------------

    BLACKLIST_EXACT = {

        "---",
        "...",
        "true",
        "false",
        "null",
        "none",
        "yes",
        "no",
    }

    # ---------------------------------------------------------

    PAYLOAD_PATTERNS = [

        # SQLi
        r"\bunion\b",
        r"\bselect\b",
        r"\bsleep\s*\(",
        r"\bbenchmark\s*\(",
        r"\bwaitfor\b",
        r"\bupdatexml\b",
        r"\bextractvalue\b",
        r"\bxp_cmdshell\b",

        # XSS
        r"<script",
        r"javascript:",
        r"onerror\s*=",
        r"onload\s*=",
        r"alert\s*\(",

        # SSTI
        r"\{\{.*\}\}",
        r"\$\{.*\}",

        # Traversal
        r"\.\./",
        r"\.\.\\\\",

        # XXE
        r"<!doctype",
        r"<!entity",

        # RCE
        r"\$\(",
        r"`.+`",

        # PHP
        r"<\?php",

        # NoSQL
        r"\$ne",
        r"\$where",

        # LDAP
        r"\*\)",

        # CRLF
        r"%0d",
        r"%0a",

        # Generic injections
        r"'\s*or\s*1",
        r"\"\s*or\s*1",
    ]

    PAYLOAD_REGEX = [
        re.compile(x, re.I)
        for x in PAYLOAD_PATTERNS
    ]

    # ---------------------------------------------------------

    @classmethod
    def looks_like_payload(cls, text):

        if not text:
            return False

        text = " ".join(text.strip().split())

        if len(text) < cls.MIN_LENGTH:
            return False

        if len(text) > cls.MAX_LENGTH:
            return False

        lower = text.lower()

        if lower in cls.BLACKLIST_EXACT:
            return False

        for prefix in cls.BLACKLIST_PREFIXES:

            if lower.startswith(prefix):
                return False

        for regex in cls.PAYLOAD_REGEX:

            if regex.search(text):
                return True

        # Generic suspicious characters

        suspicious = 0

        suspicious += "'" in text
        suspicious += '"' in text
        suspicious += ";" in text
        suspicious += "|" in text
        suspicious += "&&" in text
        suspicious += "../" in text
        suspicious += "$(" in text
        suspicious += "<" in text
        suspicious += ">" in text

        return suspicious >= 2

    # ---------------------------------------------------------

    @classmethod
    def filter_dataframe(cls, df):

        mask = df["payload"].apply(cls.looks_like_payload)

        removed = len(df) - mask.sum()

        print(f"PayloadFilter removed {removed} records")

        return df[mask].reset_index(drop=True)
