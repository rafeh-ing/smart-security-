from payload_engine.services.run_service import RunService


class RunLoader:
    """
    Loads a complete analysis run.
    """

    @staticmethod
    def latest():

        run = RunService.latest_complete()

        if run is None:
            raise FileNotFoundError(
                "No completed analysis runs found."
            )

        return {
            "path": run,
            "metadata": RunService.load_metadata(run),
            "analysis": RunService.load_analysis(run),
            "verification": RunService.load_verification(run),
            "report": RunService.load_report(run),
        }
