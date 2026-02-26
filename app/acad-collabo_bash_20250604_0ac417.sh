# Create Kubernetes secrets
kubectl create secret generic db-credentials \
  --from-literal=DB_USER=admin \
  --from-literal=DB_PASSWORD='securepassword!' \
  -n acad-collabo