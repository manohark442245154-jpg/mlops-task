import argparse
import json
import logging
import time
import numpy as np
import pandas as pd
import yaml
import sys

def setup_logging(log_file):
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

def write_metrics(output, data):
    with open(output, 'w') as f:
        json.dump(data, f, indent=2)
    print(json.dumps(data, indent=2))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--config', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--log-file', required=True)
    args = parser.parse_args()

    setup_logging(args.log_file)
    start_time = time.time()
    logging.info("Job started")

    version = "v1"

    # load config
    try:
        with open(args.config, 'r') as f:
            config = yaml.safe_load(f)
        for key in ['seed', 'window', 'version']:
            if key not in config:
                raise ValueError(f"Missing config key: {key}")
        seed = config['seed']
        window = config['window']
        version = config['version']
        np.random.seed(seed)
        logging.info(f"Config loaded - seed:{seed} window:{window} version:{version}")
    except Exception as e:
        logging.error(f"Config error: {e}")
        write_metrics(args.output, {"version": version, "status": "error", "error_message": str(e)})
        sys.exit(1)

    # load data
    try:
        df = pd.read_csv(args.input)
        if df.empty:
            raise ValueError("Input file is empty")
        if 'close' not in df.columns:
            raise ValueError("Missing required column: close")
        logging.info(f"Loaded {len(df)} rows")
    except Exception as e:
        logging.error(f"Data error: {e}")
        write_metrics(args.output, {"version": version, "status": "error", "error_message": str(e)})
        sys.exit(1)

    # rolling mean
    logging.info("Computing rolling mean")
    df['rolling_mean'] = df['close'].rolling(window=window).mean()

    # signal
    logging.info("Generating signals")
    df['signal'] = 0
    mask = df['rolling_mean'].notna()
    df.loc[mask, 'signal'] = (df.loc[mask, 'close'] > df.loc[mask, 'rolling_mean']).astype(int)

    # metrics
    rows_processed = len(df)
    signal_rate = round(df.loc[mask, 'signal'].mean(), 4)
    latency_ms = int((time.time() - start_time) * 1000)

    logging.info(f"Rows processed: {rows_processed}")
    logging.info(f"Signal rate: {signal_rate}")
    logging.info(f"Latency: {latency_ms}ms")
    logging.info("Job completed successfully")

    metrics = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": signal_rate,
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }
    write_metrics(args.output, metrics)

if __name__ == "__main__":
    main()