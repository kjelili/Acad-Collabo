# alert_rules.yml
- alert: HighMatchFailure
  expr: match_requests_failed_total > 5
  for: 10m
  labels:
    severity: critical
  annotations:
    summary: "Study group matching failing"