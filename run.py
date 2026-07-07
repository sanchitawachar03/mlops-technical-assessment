import argparse
import pandas as pd
import yaml
import csv
import time
import json
import logging
import numpy as np

# -------------------------
# CLI Arguments
# -------------------------
parser = argparse.ArgumentParser()

parser.add_argument("--input")
parser.add_argument("--config")
parser.add_argument("--output")
parser.add_argument("--log-file")

args = parser.parse_args()

# -------------------------
# Logging
# -------------------------
logging.basicConfig(
    filename=args.log_file,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

start_time = time.time()

logging.info("Job Started")

try:

    # -------------------------
    # Load Config
    # -------------------------
    with open(args.config, "r") as file:
        config = yaml.safe_load(file)

    logging.info("Config Loaded Successfully")

    # -------------------------
    # Validate Config
    # -------------------------
    required_fields = ["seed", "window", "version"]

    for field in required_fields:
        if field not in config:
            raise ValueError(f"Missing required config field: {field}")

    # Set Seed
    np.random.seed(config["seed"])

    # -------------------------
    # Read Dataset
    # -------------------------
    df = pd.read_csv(args.input)

    # Handle malformed CSV
    if len(df.columns) == 1:

        rows = []

        with open(args.input, "r") as file:
            for line in file:
                line = line.strip().strip('"')
                rows.append(next(csv.reader([line])))

        df = pd.DataFrame(rows[1:], columns=rows[0])

    # Validate close column
    if "close" not in df.columns:
        raise ValueError("Missing required column: close")

    df["close"] = df["close"].astype(float)

    logging.info(f"Rows Loaded : {len(df)}")

    # -------------------------
    # Rolling Mean
    # -------------------------
    df["rolling_mean"] = df["close"].rolling(config["window"]).mean()

    logging.info("Rolling Mean Calculated")

    # -------------------------
    # Signal Generation
    # -------------------------
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

    logging.info("Signal Generated")

    # -------------------------
    # Metrics
    # -------------------------
    rows_processed = len(df)

    signal_rate = df["signal"].mean()

    end_time = time.time()

    latency_ms = round((end_time - start_time) * 1000, 2)

    metrics = {
        "version": config["version"],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success"
    }

    logging.info(f"Signal Rate : {signal_rate}")
    logging.info("Job Completed Successfully")

    with open(args.output, "w") as file:
        json.dump(metrics, file, indent=4)

    print(json.dumps(metrics, indent=4))

except Exception as e:

    logging.error(str(e))

    error_metrics = {
        "version": "v1",
        "status": "error",
        "error_message": str(e)
    }

    with open(args.output, "w") as file:
        json.dump(error_metrics, file, indent=4)

    print(json.dumps(error_metrics, indent=4))

    raise