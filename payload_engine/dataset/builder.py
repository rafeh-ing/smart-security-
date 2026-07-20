"""
Dataset Builder
"""

from pathlib import Path

from payload_engine.parser_manager import ParserManager
from payload_engine.dataset.validator import DatasetValidator
from payload_engine.dataset.deduplicator import DatasetDeduplicator
from payload_engine.dataset.exporter import DatasetExporter
from payload_engine.classifiers.attack_classifier import AttackClassifier
from payload_engine.filters.payload_filter import PayloadFilter


class DatasetBuilder:

    def __init__(self, repositories):

        self.repositories = repositories

        self.validator = DatasetValidator()
        self.deduplicator = DatasetDeduplicator()
        self.exporter = DatasetExporter()
        self.classifier = AttackClassifier()

        self.dataset = None

    # ---------------------------------------------------------

    def build(self):

        manager = ParserManager(self.repositories)

        df = manager.run()

        print(f"\nInitial dataset : {len(df)} payloads")

        # Validation
        df = self.validator.validate(df)

        print(f"After validation : {len(df)} payloads")

        # Deduplication
        df = self.deduplicator.deduplicate(df)

        print(f"After deduplication : {len(df)} payloads")

        # Payload filtering
        df = PayloadFilter.filter_dataframe(df)

        print(f"After payload filtering : {len(df)} payloads")

        # Attack family classification
        df["attack_family"] = df["payload"].apply(
            self.classifier.classify
        )

        print(
            f"Attack families : {df['attack_family'].nunique()}"
        )

        self.dataset = df

        return df

    # ---------------------------------------------------------

    def export(self, output_dir):

        if self.dataset is None:
            raise RuntimeError("Dataset has not been built.")

        self.exporter.export_all(
            self.dataset,
            Path(output_dir),
        )
