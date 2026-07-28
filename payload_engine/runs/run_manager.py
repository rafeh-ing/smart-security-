import json
import logging
import shutil

from pathlib import Path
from datetime import datetime


logger = logging.getLogger(__name__)


class RunManager:

    ROOT = Path("runs")

    @classmethod
    def create(cls) -> Path:

        cls.ROOT.mkdir(
            parents=True,
            exist_ok=True,
        )

        run = cls.ROOT / datetime.now().strftime(
            "run_%Y_%m_%d_%H_%M_%S"
        )

        run.mkdir(exist_ok=False)

        latest = cls.ROOT / "latest"

        if latest.exists() or latest.is_symlink():
            latest.unlink()

        latest.symlink_to(run.resolve())

        logger.info(
            "Created run directory %s",
            run,
        )

        return run

    @staticmethod
    def save_json(
        run: Path,
        filename: str,
        data,
    ) -> None:

        with open(
            run / filename,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                data,
                f,
                indent=2,
                ensure_ascii=False,
                default=str,
            )

        logger.info(
            "Saved %s",
            filename,
        )

    @staticmethod
    def copy(
        run: Path,
        source: str | Path,
        name: str | None = None,
    ) -> None:

        source = Path(source)

        if not source.exists():
            raise FileNotFoundError(source)

        shutil.copy2(
            source,
            run / (name or source.name),
        )

        logger.info(
            "Copied %s",
            source.name,
        )
