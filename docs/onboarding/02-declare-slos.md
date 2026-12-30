# Prerequisite 2: Declare Service Level Objectives

**Validation**: `GET /api/services/{service_id}/slos` returns at least one SLO

```bash
curl -X POST http://localhost:8001/api/services/SVC-12345/slos \
  -H "Content-Type: application/json" \
  -d '{"service_id": "SVC-12345", "slo_type": "availability", "target": 0.999, "window_days": 30}'
```

Pick targets from what users need and what the service has achieved, not from what sounds good.
