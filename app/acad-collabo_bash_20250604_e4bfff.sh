# Install monitoring tools
helm install prometheus-stack prometheus-community/kube-prometheus-stack \
  --set grafana.adminPassword='admin' \
  -n monitoring