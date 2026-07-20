"""
Dataset Exporter
"""

from pathlib import Path


class DatasetExporter:

    # ---------------------------------------------------------

    def export_csv(self, df, output: Path):

        output.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(output, index=False)

        print(f"✓ Saved {output}")

    # ---------------------------------------------------------

    def export_parquet(self, df, output: Path):

        output.parent.mkdir(parents=True, exist_ok=True)

        df.to_parquet(output, index=False)

        print(f"✓ Saved {output}")

    # ---------------------------------------------------------

    def export_jsonl(self, df, output: Path):

        output.parent.mkdir(parents=True, exist_ok=True)

        df.to_json(
            output,
            orient="records",
            lines=True,
        )

        print(f"✓ Saved {output}")

    # ---------------------------------------------------------

    def export_all(self, df, output_dir: Path):

        output_dir.mkdir(parents=True, exist_ok=True)

        self.export_csv(
            df,
            output_dir / "payload_dataset.csv",
        )

        self.export_parquet(
            df,
            output_dir / "payload_dataset.parquet",
        )

        self.export_jsonl(
            df,
            output_dir / "payload_dataset.jsonl",
        )
