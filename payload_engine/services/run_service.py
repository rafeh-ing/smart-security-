from pathlib import Path
from datetime import datetime
import json
import shutil


class RunService:

    ROOT = Path("runs")

    @classmethod
    def create(cls):

        cls.ROOT.mkdir(
            parents=True,
            exist_ok=True,
        )

        run_id = datetime.now().strftime(
            "run_%Y_%m_%d_%H_%M_%S"
        )

        run_path = cls.ROOT / run_id

        run_path.mkdir()

        latest = cls.ROOT / "latest"

        if latest.exists() or latest.is_symlink():
            latest.unlink()

        latest.symlink_to(run_path.resolve())

        return run_id, run_path

    @staticmethod
    def save_json(
        run_path,
        filename,
        data,
    ):

        with open(run_path / filename, "w") as f:

            json.dump(
                data,
                f,
                indent=2,
                default=str,
            )

    @staticmethod
    def load_json(path):

        with open(path) as f:

            return json.load(f)

    @staticmethod
    def copy_file(
        source,
        run_path,
        filename=None,
    ):

        source = Path(source)

        shutil.copy2(
            source,
            run_path / (filename or source.name),
        )

    @staticmethod
    def save_metadata(
        run_path,
        **metadata,
    ):

        metadata.setdefault(
            "timestamp",
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )

        with open(
            run_path / "metadata.json",
            "w",
        ) as f:

            json.dump(
                metadata,
                f,
                indent=2,
            )

    @classmethod
    def list_runs(cls):

        if not cls.ROOT.exists():
            return []

        return sorted(
            cls.ROOT.glob("run_*"),
            reverse=True,
        )
