# Troubleshooting – Project 02: Three-Tier AWS Application

This document records troubleshooting checks and validation performed while building the three-tier application. It distinguishes issues that were reproduced and verified from general diagnostic checks.

## 1. EC2 access through Systems Manager Session Manager

**Symptoms to check**
- The EC2 instance does not appear as a managed node.
- Session Manager cannot establish a session.

**Checks**
1. Confirm the instance has the `EC2-SSM-Role` instance profile attached.
2. Confirm the role includes the AWS-managed `AmazonSSMManagedInstanceCore` policy.
3. Confirm the SSM Agent is installed and running.
4. Confirm the instance has outbound HTTPS connectivity to the Systems Manager endpoints. In this architecture, private application subnets use NAT Gateways for outbound internet access.

**Validation performed**
- Connected to the application instances using Session Manager without configuring public SSH access.

## 2. Application instance access to AWS Secrets Manager

**Symptoms to check**
- The Flask application cannot retrieve its database credentials.
- The AWS CLI returns an access-denied error for `secretsmanager:GetSecretValue`.

**Checks**
1. Confirm the EC2 instance is using the expected IAM instance profile.
2. Check the caller identity from the instance:

   ```bash
   aws sts get-caller-identity
   ```

3. Confirm the role's inline policy allows `secretsmanager:GetSecretValue` on the specific application secret.
4. Verify that the instance can retrieve the secret metadata/ARN without printing the secret value:

   ```bash
   aws secretsmanager get-secret-value \
     --secret-id three-tier-app/db-credentials \
     --region us-east-1 \
     --query ARN \
     --output text
   ```

**Validation performed**
- The instance assumed the `EC2-SSM-Role` role.
- The Secrets Manager request returned the secret ARN successfully.

**Security note**
- Do not paste secret values, database passwords, or access keys into terminal screenshots, GitHub, or this document.

## 3. Application-to-RDS connectivity

**Symptoms to check**
- The application endpoint fails while querying employee records.
- The application logs show a database connection timeout or authentication error.

**Checks**
1. Confirm the RDS instance is available and note its endpoint and port.
2. Confirm the RDS instance is not publicly accessible.
3. Confirm the database security group allows inbound TCP 3306 from the application security group (`app-sg`), not from an unrestricted public CIDR.
4. Confirm the application security group permits outbound traffic to the database.
5. Check the database name and username configuration, and verify that the password in Secrets Manager matches the current RDS password.
6. Review the application service logs:

   ```bash
   sudo journalctl -u three-tier-app.service -n 100 --no-pager
   ```

**Architecture reference**
- Application tier: TCP 5000 from the ALB security group.
- Database tier: TCP 3306 from the application security group.

**Validation performed**
- Both application instances successfully connected to the RDS MySQL database during implementation.
- The application returned employee records from the `employees` table.

## 4. ALB target health and Flask health endpoint

**Symptoms to check**
- A target is unhealthy in the target group.
- Requests through the ALB return an error or time out.

**Checks**
1. Confirm the target group protocol and port are HTTP 5000.
2. Confirm the health check path is `/health`.
3. Confirm the application is listening on `0.0.0.0:5000`, not only on localhost.
4. Confirm the application systemd service is running:

   ```bash
   sudo systemctl status three-tier-app.service
   ```

5. Test locally on the instance:

   ```bash
   curl -i http://localhost:5000/health
   ```

6. Confirm the application security group permits inbound TCP 5000 from the ALB security group.
7. Review the target group's health-check reason and the application logs.

**Validation performed**
- The `/health` endpoint returned HTTP 200 during testing.
- Stopping the Flask service caused the target to fail its health check.

**Important**
- The current `/health` endpoint verifies that the Flask application responds. It does not independently verify database connectivity.

## 5. Auto Scaling Group replacement behavior

**Symptoms to check**
- An EC2 instance is terminated but no replacement appears.
- A replacement instance launches but does not become healthy.

**Checks**
1. Review the ASG minimum, desired, and maximum capacity.
2. Review the ASG Activity history for launch or termination errors.
3. Confirm the Launch Template version and AMI are correct.
4. Confirm the ASG uses the two private application subnets.
5. Confirm the target group is attached to the ASG and review target health.
6. Allow the configured health-check grace period and instance warmup to complete before judging the result.

**Configuration in this project**
- Minimum: 1
- Desired: 2
- Maximum: 2
- Health checks: EC2 and ELB
- Health-check grace period: 300 seconds

**Validation performed**
- Manually terminating an ASG-managed instance caused the ASG to launch a replacement.
- Stopping the Flask service caused an ELB health-check failure, after which the unhealthy instance was replaced.
- The replacement returned to service and registered with the target group.

**Scaling note**
- The ASG maintains the configured capacity and replaces unhealthy instances. Dynamic scale-out policies are not configured, and maximum capacity is two.

## 6. Instance Refresh and Launch Template versioning

**Symptoms to check**
- New instances continue to use an older application image.
- Instance Refresh remains in progress or reports a failed update.

**Checks**
1. Confirm the intended Launch Template version is the default version.
2. Confirm the ASG references the intended Launch Template version.
3. Review Instance Refresh status, percentage complete, instances remaining to update, and status reason.
4. Review ASG Activity history and target health while the refresh is running.
5. Do not treat an in-progress refresh as successful; wait for the final status.

**Configuration recorded**
- Launch Template: `three-tier-app-lt`
- Version 2 uses AMI `ami-039fd94e988d8aa17`
- Version 2 is configured as the default version.

**Documentation note**
- Record the final Instance Refresh result only after confirming the status in the AWS console.

## 7. Private subnet outbound connectivity

**Symptoms to check**
- Package installation or external downloads fail from a private application instance.
- SSM connectivity cannot be established.

**Checks**
1. Confirm the application subnet's route table has a default route (`0.0.0.0/0`) to its NAT Gateway.
2. Confirm the NAT Gateway is in a public subnet and is available.
3. Confirm the public subnet route table has a default route to the Internet Gateway.
4. Confirm the NAT Gateway has an Elastic IP address.
5. Check DNS resolution and outbound security rules.

**Validation performed**
- Package installation and an external `curl` request succeeded from the application instance, confirming outbound connectivity at the time of testing.

## 8. Security follow-up: credentials in older AMIs

The original AMI v1 was created when the application used an environment file containing database credentials. Treat that image as potentially containing sensitive credentials.

Before considering the security cleanup complete:

1. Verify whether the old environment file is present in the current instances.
2. Verify whether AMI v2 was created after removing the old environment file.
3. Rotate the RDS password and update the Secrets Manager secret.
4. Test the application after rotation.
5. Retire AMI v1 and associated snapshots when rollback is no longer required.

Do not record actual passwords or secret values in this repository.

---

## Operational reminder

AWS resource state can change after screenshots are captured. Before documenting a deployment as healthy, recheck the current ASG instance states, target group health, RDS availability, and Instance Refresh status in the AWS console.
