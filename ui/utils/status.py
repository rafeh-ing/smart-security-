from utils.data_loader import RunData


def backend():

    return RunData.exists()


def latest_run():

    return RunData.metadata().get(
        "run",
        "-",
    )


def alert_count():

    return RunData.report().get(
        "total_alerts",
        0,
    )
