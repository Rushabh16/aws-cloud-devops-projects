# Project 02: Enterprise Three-Tier Web Application on AWS

## Architecture Diagram

![Three-tier AWS application architecture](architecture/architecture.svg)

## 1. Project Overview

Designed and deployed a three-tier web application on AWS using a segmented VPC network, an internet-facing Application Load Balancer, EC2 application servers managed by an Auto Scaling Group, and Amazon RDS for the database tier.

The application uses Python Flask and PyMySQL to retrieve employee records from Amazon RDS for MySQL. Application instances run in private subnets across two Availability Zones and retrieve database credentials from AWS Secrets Manager through an attached IAM role.

**Availability note:** The application tier spans two Availability Zones and is protected by an ALB and Auto Scaling. The RDS database in this implementation is Single-AZ, so the complete stack is not fully multi-AZ.

## 2. Objectives

- Build a three-tier AWS architecture with public and private network layers.
- Deploy application servers in private subnets across two Availability Zones.
- Distribute incoming application traffic through an Application Load Balancer.
- Configure an Auto Scaling Group to maintain application capacity and replace unhealthy instances.
- Use Amazon RDS for MySQL as the managed database.
- Retrieve database credentials securely through AWS Secrets Manager and an EC2 IAM role.
- Use AWS Systems Manager Session Manager for administration without public SSH access.
- Test instance replacement after manual termination and application health-check failure.

## 3. AWS Services Used

| AWS service | Purpose |
|---|---|
| Amazon VPC | Isolated network environment |
| Public and private subnets | Network segmentation across two Availability Zones |
| Internet Gateway | Internet connectivity for public subnets |
| NAT Gateway | Outbound internet access from private application subnets |
| Route Tables | Control traffic routing |
| Security Groups | Control traffic between application tiers |
| Application Load Balancer | Distribute HTTP application traffic and perform health checks |
| Amazon EC2 | Host the Flask application |
| Auto Scaling Group | Maintain desired capacity and replace unhealthy instances |
| EC2 Launch Template | Standardize instance configuration and AMI versions |
| Amazon RDS for MySQL | Managed relational database |
| AWS Secrets Manager | Store and retrieve database credentials |
| AWS IAM | Grant EC2 instances least-privilege access to AWS services |
| AWS Systems Manager | Secure instance administration using Session Manager |

## 4. Network Design

- **AWS Region:** US East (N. Virginia) — `us-east-1`
- **VPC:** `three-tier-vpc`
- **VPC CIDR:** `10.0.0.0/16`
- **Availability Zones:** Two

| Subnet | CIDR | Availability Zone | Purpose |
|---|---|---|---|
| Public-1 | `10.0.1.0/24` | `us-east-1a` | ALB and NAT Gateway |
| Public-2 | `10.0.2.0/24` | `us-east-1b` | ALB and NAT Gateway |
| Private-App-1 | `10.0.11.0/24` | `us-east-1a` | Application EC2 |
| Private-App-2 | `10.0.12.0/24` | `us-east-1b` | Application EC2 |
| Private-DB-1 | `10.0.21.0/24` | `us-east-1a` | RDS DB subnet group |
| Private-DB-2 | `10.0.22.0/24` | `us-east-1b` | RDS DB subnet group |

The ALB is deployed in the public subnets. Application EC2 instances are deployed in private application subnets. RDS is deployed in private database subnets and has public accessibility disabled.

Each private application subnet uses the NAT Gateway in its own Availability Zone for outbound internet access. The database route table contains the VPC local route only.

## 5. Application Architecture

The application stack consists of:

- Python Flask
- PyMySQL
- Boto3 (AWS SDK for Python)
- Amazon RDS for MySQL
- AWS Secrets Manager

### Application endpoints

| Endpoint | Purpose |
|---|---|
| `/` | Queries the `employees` table in RDS and returns employee records as JSON, including the responding server hostname |
| `/health` | Returns application health status and server hostname |

The ALB health check uses the `/health` endpoint. This endpoint confirms that the Flask application responds; it does not independently test database connectivity.

## 6. Security Groups and Traffic Flow

| Source | Destination | Port | Purpose |
|---|---|---:|---|
| Internet | ALB security group | TCP 80, 443 | Public web entry points allowed by the ALB security group |
| ALB security group | Application security group | TCP 5000 | Forward application requests to Flask |
| Application security group | Database security group | TCP 3306 | MySQL connectivity |
| EC2 IAM role | AWS Secrets Manager | HTTPS 443 outbound | Retrieve the database secret through the AWS API |

The application and database instances do not require public inbound access. The database security group accepts MySQL traffic from the application security group rather than from arbitrary IP addresses.

> HTTPS listener and HTTP-to-HTTPS redirection are not included in the completed configuration at the time this README was drafted. They can be added as a follow-up enhancement with an ACM certificate and a domain name.

## 7. RDS Configuration

- **DB identifier:** `three-tier-mysql-db`
- **Engine:** MySQL 8.4
- **Instance class:** `db.t4g.micro`
- **Storage:** 20 GB
- **Availability:** Single-AZ
- **Public access:** Disabled
- **Database:** `appdb`
- **Application table:** `employees`

The RDS instance is in the private database network and is reachable from the application tier through the database security group.

## 8. Auto Scaling Configuration

| Configuration | Value |
|---|---:|
| Auto Scaling Group | `three-tier-app-asg` |
| Launch Template | `three-tier-app-lt` |
| Minimum capacity | 1 |
| Desired capacity | 2 |
| Maximum capacity | 2 |
| Instance type | `t3.micro` |
| Application port | 5000 |
| Application subnets | Two private subnets across two AZs |

The Auto Scaling Group maintains a desired capacity of two instances. The maximum capacity is also two; dynamic scale-out beyond two instances is not configured.

### Self-healing tests performed

**Test 1 — Manual instance termination**

1. Manually terminated an EC2 instance managed by the Auto Scaling Group.
2. The Auto Scaling Group detected that capacity was below the desired value.
3. A replacement instance was launched using the configured Launch Template.
4. The replacement registered with the target group and passed health checks.

**Result:** Automatic replacement after manual termination was verified.

**Test 2 — Application health-check failure**

1. Stopped the Flask systemd service on one application instance.
2. The ALB health checks detected that the target was unhealthy.
3. The unhealthy instance was taken out of service and deregistered from the target group.
4. The Auto Scaling Group launched a replacement instance in response to the ELB health check failure.
5. The replacement instance returned to service.

**Result:** Replacement following an ELB health-check failure was verified.

## 9. Secure Database Credentials with Secrets Manager

The database credentials are stored in the Secrets Manager secret:

`three-tier-app/db-credentials`

The EC2 instances use the `EC2-SSM-Role` IAM instance profile. The role includes:

- `AmazonSSMManagedInstanceCore` for Systems Manager connectivity.
- A customer inline policy granting `secretsmanager:GetSecretValue` access to the application database secret.

The Flask application uses Boto3 and the EC2 instance role to retrieve the secret at runtime. No AWS access keys are embedded in the application.

## 10. AMI and Launch Template Deployment

- **AMI v1:** Original application image using environment-file database credentials.
- **AMI v2:** Updated application image configured to retrieve database credentials from Secrets Manager.
- **Launch Template:** `three-tier-app-lt`
- **Updated version:** Version 2, configured as the default version.
- **Deployment method:** Auto Scaling Group Instance Refresh.

The Instance Refresh completed successfully (100%). Both replacement instances are InService and the ALB target group reports both targets healthy.

The original AMI is retained temporarily as a rollback option. Review and retire it only after the updated deployment has been validated and any credentials included in the old image have been rotated.

## 11. Testing and Validation

| Test | Expected result | Recorded outcome |
|---|---|---|
| Flask health endpoint | HTTP 200 and healthy status | Verified |
| Application endpoint | Employee records returned from RDS | Verified before AMI v2 deployment |
| EC2-to-RDS connectivity | Successful MySQL connection | Verified |
| Secrets Manager retrieval | EC2 role can retrieve the secret | Verified |
| SSM Session Manager | Connect to both ASG instances | Verified |
| ALB target health | Application targets healthy | Verified during deployment |
| Manual EC2 termination | ASG launches a replacement | Verified |
| Application health-check failure | Unhealthy instance replaced | Verified |
| AMI v2 and Launch Template v2 | New instances use updated image | Verified; Instance Refresh successful at 100% and both targets healthy |

## 12. Cost Management and Cleanup

This project uses resources that can incur ongoing charges, including:

- Two NAT Gateways and their Elastic IP addresses.
- Application Load Balancer.
- EC2 instances.
- Amazon RDS instance, storage and backups.
- Data transfer and request charges.

Actual costs depend on runtime, region, storage, data processing and traffic. Low application traffic does not mean all resources are free.

Before pausing or deleting the project:

1. Confirm whether the portfolio/demo needs to remain online.
2. Stop or delete resources that are no longer required, considering their dependencies.
3. Delete NAT Gateways when they are no longer needed and release their associated Elastic IP addresses if unused.
4. Stop or delete RDS only after considering storage, backup and data-retention requirements.
5. Review AMIs and snapshots and remove obsolete images only after rollback is no longer needed.
6. Check AWS Billing and Cost Explorer to confirm charges.

## 13. Key Learnings

- VPC CIDR planning, subnetting and route-table associations.
- Public versus private subnet behavior.
- Internet Gateway and NAT Gateway routing.
- Security Group references for tier-to-tier access.
- Application Load Balancer target registration, health checks and draining.
- EC2 Auto Scaling Group desired capacity and self-healing.
- Amazon RDS deployment and private database connectivity.
- IAM instance profiles and least-privilege permissions.
- AWS Secrets Manager integration with Boto3.
- AMI creation, Launch Template versioning and Instance Refresh.
- Secure EC2 administration with Systems Manager Session Manager.

## 14. Project Status

**Core architecture and application deployment:** Implemented and tested.

**Final deployment validation:** Instance Refresh completed successfully and both targets are healthy. HTTPS is deferred because no custom domain is available.

**Optional enhancement:** Configure HTTPS on the ALB if a suitable domain name and ACM certificate become available.
