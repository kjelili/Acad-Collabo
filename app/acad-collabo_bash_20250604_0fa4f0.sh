# 1. Provision infrastructure
cd terraform
terraform init
terraform apply

# 2. Configure Kubernetes context
aws eks update-kubeconfig --name acad-collabo-cluster

# 3. Deploy base components
kubectl apply -f k8s/base/

# 4. Install Helm chart
helm install acad-collabo ./charts/acad-collabo \
  -n acad-collabo \
  --create-namespace \
  --values ./charts/acad-collabo/prod-values.yaml

# 5. Verify deployment
kubectl get pods -n acad-collabo
kubectl get ingress -n acad-collabo