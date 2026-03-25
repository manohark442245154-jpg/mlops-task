# MLOps Task — Sentiment Signal Pipeline

## Local Run
pip install -r requirements.txt
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Docker Build and Run
docker build -t mlops-task .
docker run --rm mlops-task

## Example metrics.json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4990,
  "latency_ms": 127,
  "seed": 42,
  "status": "success"
}