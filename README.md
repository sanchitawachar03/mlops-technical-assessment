# MLOps Technical Assessment

## Project Overview

This project implements a simple batch MLOps pipeline in Python.

Features:
- Load configuration from YAML
- Read OHLCV CSV data
- Compute rolling mean on close prices
- Generate binary trading signal
- Produce metrics.json
- Generate run.log
- Docker support

---

## Requirements

- Python 3.9+
- pandas
- numpy
- PyYAML

---

## Local Run

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## Docker Build

```bash
docker build -t mlops-task .
```

---

## Docker Run

```bash
docker run --rm mlops-task
```

---

## Sample metrics.json

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.4989,
    "latency_ms": 108.14,
    "seed": 42,
    "status": "success"
}
```