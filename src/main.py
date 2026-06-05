import json
import os
import pandas as pd

from schema_validator import SchemaValidator
from backtester import Backtester
from sample_data_generator import write_sample_market_data


CONFIG_PATH = "config/setup_submission.json"
DATA_PATH = "data/sample_market_data.csv"
GENERATE_SAMPLE_DATA_IF_MISSING = True


def main():

    with open(
        CONFIG_PATH,
        "r",
        encoding="utf-8"
    ) as file:
        config = json.load(file)

    if not os.path.exists(DATA_PATH):
        if GENERATE_SAMPLE_DATA_IF_MISSING:
            data = write_sample_market_data(DATA_PATH)
        else:
            raise FileNotFoundError(DATA_PATH)
    else:
        data = pd.read_csv(DATA_PATH)

    setup_validation = SchemaValidator.validate_setup(config)
    data_validation = SchemaValidator.validate_market_data(data)

    validation_report = {
        "setup_validation": setup_validation,
        "market_data_validation": data_validation,
        "valid": setup_validation["valid"] and data_validation["valid"]
    }

    os.makedirs("outputs", exist_ok=True)

    with open(
        "outputs/setup_validation_report.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            validation_report,
            file,
            indent=4,
            default=str
        )

    if not validation_report["valid"]:
        print("Validation Failed")
        print(json.dumps(validation_report, indent=4))
        return

    print("Validation Successful")

    backtester = Backtester(config)
    backtester.run(data)

    print("Backtest Completed")


if __name__ == "__main__":
    main()
