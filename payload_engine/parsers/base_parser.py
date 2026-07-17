"""
Base parser for all payload repositories.

Every parser should inherit from this class and use
create_record() to build the universal payload dataset.
"""

from __future__ import annotations

import hashlib
import uuid
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class BaseParser(ABC):

    # ------------------------------------------------------------------
    # Universal payload schema
    # ------------------------------------------------------------------

    COLUMNS = [

        # Identity
        "payload_id",
        "payload",
        "payload_hash",

        # Source
        "source",
        "repository",
        "source_file",
        "source_path",

        # Vulnerability
        "category",
        "subcategory",
        "technique",
        "attack_type",
        "cwe",
        "owasp",
        "capec",

        # Target
        "dbms",
        "os",
        "language",
        "platform",

        # Context
        "context",
        "parameter_type",
        "http_method",
        "encoding",

        # Metadata
        "title",
        "vector",
        "clause",
        "where",
        "risk",
        "level",

        # Payload properties
        "length",
        "complexity",
        "quality_score",

        # Documentation
        "description",
        "notes",
        "references",
        "author",

        # Tags
        "tags",

        # Verification
        "verified",
        "verification_tool",
        "success_rate",
        "average_response_time",

        # Ranking
        "rank_score",
        "times_used",
        "times_success",
    ]

    # ------------------------------------------------------------------

    def __init__(self, root_directory):

        self.root_directory = Path(root_directory)

        self.records = []

    # ------------------------------------------------------------------

    @abstractmethod
    def parse(self):
        """Implemented by subclasses."""
        pass

    # ------------------------------------------------------------------

    def scan_files(self):

        extensions = getattr(self, "SUPPORTED_EXTENSIONS", [])

        files = []

        for ext in extensions:
            files.extend(
                self.root_directory.rglob(f"*{ext}")
            )

        return sorted(files)

    # ------------------------------------------------------------------

    @staticmethod
    def normalize_text(text):

        if text is None:
            return ""

        return " ".join(str(text).split()).strip()

    # ------------------------------------------------------------------

    @staticmethod
    def payload_hash(payload):

        return hashlib.sha256(
            payload.encode("utf-8")
        ).hexdigest()

    # ------------------------------------------------------------------

    def create_record(self, **kwargs):

        record = {
            column: None
            for column in self.COLUMNS
        }

        record.update(kwargs)

        from payload_engine.normalizers.payload_normalizer import PayloadNormalizer

        payload = PayloadNormalizer.normalize(
              record.get("payload", "")
)

        record["payload"] = payload

        record["length"] = len(payload)

        record["payload_hash"] = self.payload_hash(payload)

        if not record.get("payload_id"):

            record["payload_id"] = str(
                uuid.uuid4()
            )

        if record.get("tags") is None:

            record["tags"] = []

        self.records.append(record)

    # ------------------------------------------------------------------

    def dataframe(self):

        return pd.DataFrame(
            self.records,
            columns=self.COLUMNS,
        )

    # ------------------------------------------------------------------

    def save_csv(self, output_path):

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.dataframe().to_csv(
            output_path,
            index=False,
        )

        print(f"Saved {len(self.records)} records -> {output_path}")
