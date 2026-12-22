# AWS Cloud & DevOps Projects

A hands-on learning portfolio covering AWS Cloud, DevOps, Infrastructure as Code, CI/CD, containerization, Kubernetes, monitoring, and security.

## Project Roadmap

| # | Project | AWS Services | Status |
|---|---|---|---|
| 01 | [Static Website Hosting](01-static-website/) | S3, CloudFront | Deployed |
| 02 | [Three-Tier Application](02-three-tier-app/) | VPC, ALB, EC2, Auto Scaling, RDS, Systems Manager | Completed (test environment cleaned up) |
| 03 | [Serverless Employee Management API](03-serverless-api/) | API Gateway HTTP API, Lambda, DynamoDB, IAM, CloudWatch | Implemented and tested (API Gateway deleted; remaining cleanup pending) |
| 04 | Event-Driven Architecture | S3, Lambda, SNS | Planned |
| 05 | Infrastructure as Code | Terraform, S3 Backend, State Locking | Planned |
| 06 | CI/CD Pipeline | GitHub Actions, AWS IAM OIDC | Planned |
| 07 | Containerized Application | Docker, ECS, ECR, ALB | Planned |
| 08 | Kubernetes Deployment | EKS, Helm, Ingress, HPA | Planned |
| 09 | Cloud Monitoring | CloudWatch, Logs, Metrics, Alarms | Planned |
| 10 | AWS Security & Cost Optimization | IAM, Secrets Manager, Budgets | Planned |

## Technologies

- **Cloud:** Amazon Web Services (AWS)
- **Infrastructure as Code:** Terraform
- **CI/CD:** GitHub Actions
- **Containers:** Docker, Amazon ECS, Amazon ECR
- **Orchestration:** Kubernetes, Amazon EKS, Helm
- **Monitoring:** Amazon CloudWatch
- **Scripting:** Python, Bash
- **Version Control:** Git, GitHub

## Project Objectives

- Build practical AWS cloud architectures.
- Implement infrastructure using Terraform.
- Automate application deployments using CI/CD.
- Understand Docker and Kubernetes deployments.
- Implement cloud monitoring and security.
- Practice AWS cost optimization and resource management.

## Cost Management

Projects are designed with cost awareness. Resources are kept only when needed for demonstration; temporary resources are removed after testing where appropriate.

- AWS Region: US East (N. Virginia) — `us-east-1`
- Target total budget: ₹5,000
- Project 01 static website is intended to remain deployed.
- Project 02's temporary high-cost infrastructure was cleaned up after testing.
- Project 03's API Gateway HTTP API was deleted after testing; Lambda, DynamoDB, CloudWatch, and project-specific IAM cleanup remains pending.
- Check AWS Billing and Cost Explorer regularly. Usage, storage, and requests may still incur charges; free-tier eligibility depends on the account and current AWS terms.

## Repository Structure

```text
aws-cloud-devops-projects/
├── 01-static-website/
├── 02-three-tier-app/
├── 03-serverless-api/
├── 04-event-driven/
├── 05-terraform-infrastructure/
├── 06-cicd-pipeline/
├── 07-docker-ecs/
├── 08-kubernetes-eks/
├── 09-cloudwatch-monitoring/
├── 10-security-cost/
└── screenshots/
```

## Learning Approach

Each project will include:

1. Problem statement and objectives.
2. Architecture diagram.
3. AWS services and configurations.
4. Step-by-step implementation.
5. Testing and validation.
6. Cost estimation.
7. Cleanup instructions.
8. Key learnings.

---

**Note:** This repository documents hands-on AWS Cloud and DevOps learning projects. Project status reflects implementation and resource lifecycle; a completed project does not necessarily mean its AWS resources remain deployed.
