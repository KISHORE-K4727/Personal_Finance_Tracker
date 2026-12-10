import logging
import logging.config
import yaml

from pathlib import Path


def setup_logging():

    config_path = Path(__file__).parent / "logging.yaml"

    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    logging.config.dictConfig(config)

    return logging.getLogger("finance_tracker")