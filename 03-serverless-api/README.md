# Project 03 – Serverless Employee Management API

## Overview

A serverless CRUD API built with Amazon API Gateway (HTTP API), AWS Lambda (Python), and Amazon DynamoDB. The API exposes employee-management operations without requiring EC2 instances, load balancers, NAT gateways, or an RDS database.

## Architecture

```text
Client (PowerShell / HTTP)
          |
          | HTTPS
          v
Amazon API Gateway (HTTP API)
          |
          v
AWS Lambda – employee-management-api
          |
          | Boto3
          v
Amazon DynamoDB – employees
```

## AWS resources

| Resource | Name / configuration |
|---|---|
| Region | us-east-1 |
| API Gateway | employee-management-http-api |
| API stage | $default (auto-deploy enabled) |
| Lambda function | employee-management-api |
| Lambda runtime | Python 3.14 |
| Lambda execution role | lambda-employee-api-role |
| DynamoDB table | employees |
| DynamoDB partition key | employeeId (String) |
| DynamoDB capacity mode | On-demand |
| CloudWatch log group | /aws/lambda/employee-management-api |
| CloudWatch log retention | 3 days |

## API endpoints

| Method | Route | Operation |
|---|---|---|
| POST | /employees | Create an employee |
| GET | /employees | List employees |
| GET | /employees/{id} | Retrieve an employee by ID |
| PUT | /employees/{id} | Update an employee |
| DELETE | /employees/{id} | Delete an employee |

All five operations were tested through the API Gateway invoke URL using local Windows PowerShell. Create, list, get-by-ID, update, and delete succeeded. A subsequent GET for the deleted employee returned HTTP 404 as expected.

## IAM and access

The Lambda function uses the execution role `lambda-employee-api-role`. Its permissions include CloudWatch logging and table-scoped DynamoDB operations. The DynamoDB access policy was updated during troubleshooting to include `dynamodb:DescribeTable` for the table metadata inspection performed by the code.

## Monitoring

Lambda logs are sent to CloudWatch Logs. The log group was verified and configured with a 3-day retention period. Lambda metrics were reviewed over the last 12 hours: 22 invocations, 0 errors, 100% success rate, 0 throttles, and maximum concurrency of 1 at the time of review. Metrics are time-window dependent and these values are an implementation-time observation, not a permanent service guarantee.

## Security considerations

- The HTTP API currently has no authorizer attached; routes are unauthenticated.
- Do not publish or share the live invoke URL as a production endpoint.
- Add an appropriate authorizer, request validation, throttling, and abuse protections before production use.
- Never commit AWS credentials, secrets, or sensitive employee data.
- Review and remove project-specific IAM resources when cleaning up AWS resources.

## Cost considerations

The design avoids always-on EC2, ALB, NAT Gateway, and RDS resources. API Gateway, Lambda, DynamoDB, and CloudWatch can still incur usage or storage charges. Review AWS Billing and Cost Explorer; free-tier eligibility and allowances depend on the account and current AWS terms.

## Project status

**Implementation and functional API testing completed.** CloudWatch log retention and Lambda metrics reviewed. GitHub evidence, final security review, and AWS resource cleanup remain to be completed.

## Repository structure

Planned supporting files:

- `lambda/` – Lambda source and dependency information
- `architecture/` – architecture diagram
- `screenshots/` – AWS configuration and test evidence
- `test-cases/` – API test cases and results
- `troubleshooting/` – issues encountered and resolutions
