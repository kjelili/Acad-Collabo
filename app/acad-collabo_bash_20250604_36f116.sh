# Install network policies
kubectl apply -f https://raw.githubusercontent.com/ahmetb/kubernetes-network-policy-recipes/master/deny-all-ingress.yaml
kubectl apply -f k8s/security/allow-frontend-to-backend.yaml

# Enable Pod Security Standards
kubectl label ns acad-collabo pod-security.kubernetes.io/enforce=baseline