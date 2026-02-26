# Acad Collabo

**Acad Collabo** is a cloud-native academic collaboration platform featuring:
- Kubernetes and Terraform deployment
- CI/CD via GitLab Pipelines
- AWS-native infrastructure using EKS and RDS

## Deployment Instructions

### Prerequisites
- Docker & Docker Compose
- Terraform CLI
- AWS CLI with credentials
- GitLab Runner (if using CI)

### Steps

1. **Build Services**
```bash
docker-compose up --build
```

2. **Terraform Init and Apply**
```bash
cd terraform
terraform init
terraform apply
```

3. **CI/CD**
Push to GitLab and the `.gitlab-ci.yml` pipeline handles build & deployment.
