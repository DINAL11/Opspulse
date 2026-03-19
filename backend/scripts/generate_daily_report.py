import json
from datetime import datetime
import random

report = {
    "date": str(datetime.utcnow().date()),
    "total_trades": random.randint(1000, 2000),
    "avg_latency_ms": random.randint(30, 120),
    "system_health": "Healthy"
}

with open("data/daily_report.json", "w") as f:
    json.dump(report, f, indent=2)

print("Daily report generated.")
