# Project 02 – AWS Three-Tier Application
## End-to-End Implementation Checklist

**AWS Region:** `us-east-1`  
**VPC:** `three-tier-vpc`  
**Application:** Python Flask + MySQL  
**Architecture:** ALB → EC2 Auto Scaling Group → RDS

> Mark a task complete only after verifying it in AWS or GitHub. Items marked for final verification should not be treated as completed until checked.

---

## 1. Pre-Implementation Planning

- [ ] Define the application architecture.
- [ ] Select AWS Region (`us-east-1`).
- [ ] Plan VPC CIDR (`10.0.0.0/16`).
- [ ] Identify two Availability Zones.
- [ ] Plan public, private application, and private database subnets.
- [ ] Plan security group communication between tiers.
- [ ] Estimate AWS costs.
- [ ] Configure AWS Budget alerts.
- [ ] Confirm that existing resources will not conflict with the project.

## 2. VPC and Networking

### VPC
- [ ] Create VPC: `three-tier-vpc`.
- [ ] Configure CIDR: `10.0.0.0/16`.
- [ ] Enable DNS resolution.
- [ ] Enable DNS hostnames.

### Subnets

| Subnet | CIDR | AZ | Completed |
|---|---|---|---|
| Public-1 | `10.0.1.0/24` | us-east-1a | [ ] |
| Public-2 | `10.0.2.0/24` | us-east-1b | [ ] |
| Private-App-1 | `10.0.11.0/24` | us-east-1a | [ ] |
| Private-App-2 | `10.0.12.0/24` | us-east-1b | [ ] |
| Private-DB-1 | `10.0.21.0/24` | us-east-1a | [ ] |
| Private-DB-2 | `10.0.22.0/24` | us-east-1b | [ ] |

### Internet Gateway
- [ ] Create Internet Gateway.
- [ ] Attach IGW to `three-tier-vpc`.

### NAT Gateways
- [ ] Allocate Elastic IP for NAT Gateway 1.
- [ ] Create NAT Gateway 1 in Public-1.
- [ ] Allocate Elastic IP for NAT Gateway 2.
- [ ] Create NAT Gateway 2 in Public-2.
- [ ] Wait until both NAT Gateways become Available.

### Route Tables
- [ ] Create public route table.
- [ ] Add `0.0.0.0/0 → Internet Gateway`.
- [ ] Associate both public subnets.
- [ ] Create private application route table for AZ-1.
- [ ] Add `0.0.0.0/0 → NAT Gateway 1`.
- [ ] Associate Private-App-1.
- [ ] Create private application route table for AZ-2.
- [ ] Add `0.0.0.0/0 → NAT Gateway 2`.
- [ ] Associate Private-App-2.
- [ ] Create private database route table.
- [ ] Keep only the VPC local route.
- [ ] Associate both database subnets.

### Network Validation
- [ ] Verify subnet associations.
- [ ] Verify default routes.
- [ ] Verify NAT Gateway status.
- [ ] Verify public subnet internet routing.
- [ ] Verify private application subnet outbound connectivity.

## 3. Security Groups

### ALB Security Group – `alb-sg`
- [ ] Allow inbound HTTP TCP 80 from `0.0.0.0/0`.
- [ ] Configure outbound traffic.
- [ ] Do not expose application or database ports publicly.

### Application Security Group – `app-sg`
- [ ] Allow inbound TCP 5000 from `alb-sg`.
- [ ] Configure outbound connectivity.
- [ ] Do not allow public SSH access.

### Database Security Group – `db-sg`
- [ ] Allow inbound MySQL TCP 3306 from `app-sg`.
- [ ] Do not allow public database access.
- [ ] Verify that no unrestricted inbound database rule exists.

### Security Validation
- [ ] Verify ALB → Application communication.
- [ ] Verify Application → RDS communication.
- [ ] Verify database is not publicly accessible.

## 4. IAM and Systems Manager

### IAM Role
- [ ] Create IAM role: `EC2-SSM-Role`.
- [ ] Select EC2 as the trusted entity.
- [ ] Attach `AmazonSSMManagedInstanceCore`.
- [ ] Create an instance profile.
- [ ] Verify the instance profile is available.

### SSM Validation
- [ ] Attach the instance profile to EC2.
- [ ] Verify SSM Agent status.
- [ ] Verify outbound HTTPS connectivity.
- [ ] Connect through Systems Manager Session Manager.
- [ ] Confirm that SSH access is not required.

## 5. Amazon RDS

- [ ] Create DB subnet group: `three-tier-db-subnet-group`.
- [ ] Add both private database subnets.
- [ ] Select MySQL engine.
- [ ] Configure DB identifier: `three-tier-mysql-db`.
- [ ] Configure instance class: `db.t4g.micro`.
- [ ] Configure storage: 20 GB.
- [ ] Select Single-AZ deployment.
- [ ] Disable public accessibility.
- [ ] Attach `db-sg`.
- [ ] Enable encryption.
- [ ] Configure automated backup retention.
- [ ] Set and securely store the master password.
- [ ] Create the RDS instance.
- [ ] Wait until the database becomes Available.

### Database Configuration
- [ ] Connect to MySQL from an authorized environment.
- [ ] Create database `appdb`.
- [ ] Create table `employees`.
- [ ] Insert sample employee records.
- [ ] Verify records can be queried.
- [ ] Test EC2-to-RDS connectivity.

## 6. Application Development and Deployment

### Initial EC2 Deployment
- [ ] Launch initial EC2 instance in Private-App-1.
- [ ] Launch initial EC2 instance in Private-App-2.
- [ ] Select Amazon Linux 2023.
- [ ] Select `t3.micro`.
- [ ] Disable public IP assignment.
- [ ] Attach `app-sg`.
- [ ] Attach `EC2-SSM-Role`.
- [ ] Connect using Session Manager.

### Install Dependencies
- [ ] Install Python.
- [ ] Install pip.
- [ ] Install Git if required.
- [ ] Create application directory: `/opt/three-tier-app`.
- [ ] Create Python virtual environment.
- [ ] Install Flask.
- [ ] Install PyMySQL.
- [ ] Install Boto3.

### Flask Application
- [ ] Create `app.py`.
- [ ] Configure Flask application.
- [ ] Configure MySQL connectivity.
- [ ] Implement `/` endpoint.
- [ ] Implement `/health` endpoint.
- [ ] Configure application to listen on `0.0.0.0:5000`.
- [ ] Test application locally.
- [ ] Verify employee records are returned.
- [ ] Verify `/health` returns HTTP 200.

### Systemd Service
- [ ] Create `three-tier-app.service`.
- [ ] Configure application startup.
- [ ] Enable service at boot.
- [ ] Start the service.
- [ ] Verify service status.
- [ ] Verify application logs.

## 7. Application Load Balancer

- [ ] Create target group: `three-tier-app-tg`.
- [ ] Select instance target type.
- [ ] Configure HTTP protocol.
- [ ] Configure application port 5000.
- [ ] Configure health check path `/health`.
- [ ] Create internet-facing Application Load Balancer.
- [ ] Select both public subnets.
- [ ] Attach `alb-sg`.
- [ ] Configure HTTP listener on port 80.
- [ ] Forward traffic to `three-tier-app-tg`.
- [ ] Register application instances.
- [ ] Verify target health.
- [ ] Test application using ALB DNS.

## 8. Auto Scaling Group

### Launch Template
- [ ] Create AMI from the working application instance.
- [ ] Create Launch Template: `three-tier-app-lt`.
- [ ] Select the application AMI.
- [ ] Configure instance type `t3.micro`.
- [ ] Attach `app-sg`.
- [ ] Attach `EC2-SSM-Role`.
- [ ] Do not configure a public IP.
- [ ] Do not require an SSH key pair.
- [ ] Require IMDSv2.
- [ ] Create and verify Launch Template.

### Auto Scaling Group
- [ ] Create ASG: `three-tier-app-asg`.
- [ ] Select the Launch Template.
- [ ] Select both private application subnets.
- [ ] Configure minimum capacity: 1.
- [ ] Configure desired capacity: 2.
- [ ] Configure maximum capacity: 2.
- [ ] Attach `three-tier-app-tg`.
- [ ] Enable EC2 health checks.
- [ ] Enable ELB health checks.
- [ ] Configure health-check grace period: 300 seconds.
- [ ] Create ASG.
- [ ] Verify both instances are InService.
- [ ] Verify both targets are healthy.
- [ ] Verify instances are distributed across two AZs.

## 9. Auto Scaling and Self-Healing Tests

### Manual Termination Test
- [ ] Select an ASG-managed EC2 instance.
- [ ] Manually terminate the instance.
- [ ] Check ASG Activity History.
- [ ] Verify a replacement instance launches.
- [ ] Verify the replacement registers with the target group.
- [ ] Verify target health becomes Healthy.

### Application Failure Test
- [ ] Connect to an application instance using SSM.
- [ ] Stop the Flask systemd service.
- [ ] Verify the ALB health check fails.
- [ ] Verify the ASG responds to the ELB health-check failure.
- [ ] Verify a replacement instance launches.
- [ ] Verify the replacement becomes healthy.

## 10. Secrets Manager and Application Security

### Secrets Manager
- [ ] Create secret: `three-tier-app/db-credentials`.
- [ ] Store database credentials securely.
- [ ] Use the AWS-managed KMS key or an approved encryption key.
- [ ] Add IAM permission for `secretsmanager:GetSecretValue`.
- [ ] Restrict permission to the specific application secret.
- [ ] Verify the EC2 instance assumes `EC2-SSM-Role`.
- [ ] Verify secret retrieval without displaying its value.

### Application Migration
- [ ] Update `app.py` to retrieve credentials using Boto3.
- [ ] Remove hardcoded database credentials.
- [ ] Remove obsolete environment-file dependency.
- [ ] Test application connectivity to RDS.
- [ ] Verify `/health`.
- [ ] Verify employee records from `/`.

## 11. AMI and Launch Template Versioning

- [ ] Create updated AMI v2.
- [ ] Verify the AMI creation process did not capture obsolete credentials.
- [ ] Create Launch Template version 2.
- [ ] Configure AMI v2 in version 2.
- [ ] Set version 2 as the default.
- [ ] Update ASG to use Launch Template version 2.
- [ ] Start Instance Refresh.
- [ ] Configure minimum healthy percentage.
- [ ] Configure maximum healthy percentage.
- [ ] Configure instance warmup.
- [ ] Monitor refresh progress.
- [ ] Wait for final Successful status.
- [ ] Verify both instances use the updated Launch Template.
- [ ] Verify both targets are healthy.
- [ ] Test the application through ALB again.

## 12. Final Application Validation

- [ ] Open the ALB DNS endpoint.
- [ ] Verify the home endpoint returns employee records.
- [ ] Verify the backend hostname is returned.
- [ ] Verify `/health` returns HTTP 200.
- [ ] Verify both application targets are healthy.
- [ ] Verify EC2-to-RDS connectivity.
- [ ] Verify Secrets Manager retrieval.
- [ ] Verify SSM access to both instances.
- [ ] Verify ASG desired capacity is maintained.
- [ ] Verify no application errors in systemd logs.

## 13. Security Review

- [ ] Confirm RDS public accessibility is disabled.
- [ ] Confirm database access is restricted to `app-sg`.
- [ ] Confirm application access is restricted to `alb-sg`.
- [ ] Confirm no public SSH access exists.
- [ ] Confirm EC2 uses an IAM instance profile.
- [ ] Confirm no AWS access keys are hardcoded.
- [ ] Check current instances for obsolete credential files.
- [ ] Review AMI v1 for sensitive data.
- [ ] Verify AMI v2 does not contain obsolete credentials.
- [ ] Rotate the RDS password if it was present in an older AMI.
- [ ] Update Secrets Manager after password rotation.
- [ ] Retest application connectivity after rotation.
- [ ] Retire old AMIs and snapshots after rollback is no longer required.

## 14. GitHub Documentation

### Project Structure
- [ ] Add project README.
- [ ] Add architecture diagram.
- [ ] Add application source code.
- [ ] Add `requirements.txt`.
- [ ] Add troubleshooting documentation.
- [ ] Add AWS implementation screenshots.
- [ ] Ensure no passwords, secret values, access keys, or sensitive data are committed.

### Screenshots
- [ ] VPC and subnet configuration.
- [ ] Route table configuration.
- [ ] NAT Gateway configuration.
- [ ] Security group rules.
- [ ] RDS overview and connectivity.
- [ ] RDS security group.
- [ ] ALB overview.
- [ ] ALB listeners.
- [ ] Target group health.
- [ ] IAM role and policies.
- [ ] Secrets Manager secret metadata (not its value).
- [ ] Launch Template configuration.
- [ ] Auto Scaling Group configuration.
- [ ] ASG instance management.
- [ ] Successful Instance Refresh.
- [ ] ASG Activity History.

### Repository Status
- [ ] Update Project 02 status in root README.
- [ ] Verify project README reflects actual implementation.
- [ ] Verify architecture diagram reference.
- [ ] Verify screenshots are linked where useful.
- [ ] Verify GitHub repository contains no sensitive information.

## 15. Cost Management and Cleanup

- [ ] Review AWS Billing and Cost Explorer.
- [ ] Check NAT Gateway charges.
- [ ] Check ALB charges.
- [ ] Check EC2 charges.
- [ ] Check RDS instance and storage charges.
- [ ] Check Elastic IP charges.
- [ ] Decide which resources must remain running.
- [ ] Stop or delete resources no longer needed.
- [ ] Delete NAT Gateways if no longer required.
- [ ] Release unused Elastic IP addresses.
- [ ] Stop or delete RDS only after considering data retention.
- [ ] Remove obsolete AMIs and snapshots when safe.
- [ ] Verify resource deletion and billing impact.

---

## Final Project Sign-Off

| Area | Status |
|---|---|
| VPC and Networking | Implemented |
| Security Groups | Implemented |
| IAM and SSM | Implemented |
| RDS | Implemented |
| Flask Application | Implemented |
| Application Load Balancer | Implemented |
| Auto Scaling Group | Implemented |
| Self-Healing Tests | Tested |
| Secrets Manager | Implemented |
| AMI v2 and Launch Template v2 | Implemented |
| Instance Refresh | Verify latest AWS status |
| Final Security Review | Pending verification |
| GitHub Documentation | Updated; final review recommended |
| Cost Review | Ongoing |

**Reminder:** AWS resource state can change after screenshots are captured. Recheck current ASG instance states, target group health, RDS availability, and Instance Refresh status before documenting the deployment as healthy.
