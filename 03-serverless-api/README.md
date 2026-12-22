# Project 03 – Serverless Employee Management API

## Overview

A serverless CRUD API built with Amazon API Gateway (HTTP API), AWS Lambda (Python), and Amazon DynamoDB. The project demonstrates how to create, retrieve, list, update, and delete employee records without managing EC2 instances or an application server.

The API was deployed and functionally tested in AWS. After collecting the implementation evidence, the API Gateway HTTP API was deleted as part of the cleanup process. The project source code, test cases, architecture diagram, and screenshots remain available in this repository.

## Architecture

![Serverless Employee Management API architecture](architecture/architecture.svg)

Request flow:

1. A client sends an HTTPS request to an API Gateway HTTP API route.
2. API Gateway invokes the `employee-management-api` Lambda function.
3. Lambda uses Boto3 to perform the requested operation on the `employees` DynamoDB table.
4. Lambda returns an HTTP status code and JSON response to the client.
5. Lambda execution logs are sent to CloudWatch Logs.

## AWS resources and configuration

| Resource | Name / configuration |
|---|---|
| AWS Region | `us-east-1` |
| API Gateway | `employee-management-http-api` (HTTP API; deleted after testing) |
| API stage | `$default` (auto-deploy enabled) |
| Lambda function | `employee-management-api` |
| Lambda runtime | Python 3.14 |
| Lambda execution role | `lambda-employee-api-role` |
| DynamoDB table | `employees` |
| Partition key | `employeeId` (String) |
| DynamoDB capacity mode | On-demand |
| CloudWatch log group | `/aws/lambda/employee-management-api` |
| CloudWatch log retention | 3 days |

## API endpoints implemented and tested

| Method | Route | Operation | Expected success response |
|---|---|---|---|
| POST | `/employees` | Create an employee | `201` |
| GET | `/employees` | List employees | `200` |
| GET | `/employees/{id}` | Retrieve an employee by ID | `200` |
| PUT | `/employees/{id}` | Update an employee | `200` |
| DELETE | `/employees/{id}` | Delete an employee | `200` |

All five operations were tested through the API Gateway invoke URL using Windows PowerShell. Create, list, get-by-ID, update, and delete operations succeeded. A subsequent GET request for the deleted employee returned HTTP `404` with an employee-not-found response, as expected.

The PowerShell commands and test results are documented in [API test cases](test-cases/api-tests.md).

## Lambda implementation

The Lambda handler uses the HTTP method and request path to determine which CRUD operation to perform. It uses:

- `PutItem` to create an employee record.
- `Scan` to list employee records.
- `GetItem` to retrieve an employee by ID.
- `UpdateItem` to update employee details.
- `DeleteItem` to delete an employee record.

The complete deployed handler is available in [lambda/lambda_function.py](lambda/lambda_function.py).

## IAM and access

The Lambda function used the execution role `lambda-employee-api-role`. The role included the AWS Lambda basic execution policy for CloudWatch logging and a table-scoped DynamoDB access policy. The DynamoDB policy also included `dynamodb:DescribeTable`, which was needed by the diagnostic key-schema inspection in the Lambda code.

The API had no authorizer configured. Its routes were unauthenticated while deployed. This is a learning-project implementation, not a production-ready public API.

## Monitoring

Lambda logs were sent to the CloudWatch log group `/aws/lambda/employee-management-api`, configured with a 3-day retention period.

During a review of the last 12 hours, the Lambda metrics showed:

- 22 invocations
- 0 errors
- 100% success rate
- 0 throttles
- Maximum concurrency of 1
- Average duration of approximately 270 ms
- Maximum duration of approximately 700 ms

These are point-in-time observations from the test period, not ongoing service guarantees.

## Security considerations and limitations

- No API Gateway authorizer or authentication mechanism was configured.
- Do not use this implementation as-is for a production or sensitive-data API.
- A production version should add authentication/authorization, request validation, suitable throttling, and abuse protections.
- Do not commit AWS credentials, secrets, live endpoint details, or sensitive employee information.
- The API Gateway HTTP API was deleted after testing. The endpoint shown in the screenshots is historical evidence and is no longer intended to be used.

## Cost considerations

The design avoids always-on EC2 instances, load balancers, NAT Gateways, and RDS. However, API Gateway, Lambda, DynamoDB, and CloudWatch may incur usage or storage charges while provisioned or used. Charges and free-tier eligibility depend on account usage and current AWS pricing. Check AWS Billing and Cost Explorer rather than assuming the project has zero cost.

## Project status

**Implementation, CRUD testing, monitoring review, and GitHub evidence upload completed.** The API Gateway HTTP API has been deleted after testing. Remaining AWS resource cleanup (Lambda, DynamoDB, CloudWatch log group, and project-specific IAM resources) is pending.

## Repository structure

- `lambda/` – Lambda source code
- `architecture/` – architecture diagram
- `screenshots/` – AWS configuration and test evidence
- `test-cases/` – API test commands and results
- `troubleshooting/` – issues encountered and resolutions

## Screenshots

The screenshots below document the AWS setup and tests performed before the API Gateway HTTP API was deleted.

| Screenshot | Evidence |
|---|---|
| [01 – DynamoDB table](screenshots/01-dynamodb-table.png) | DynamoDB table configuration |
| [02 – Lambda IAM role](screenshots/02-lambda-iam-role.png) | Lambda execution role |
| [03 – DynamoDB IAM policy](screenshots/03-dynamodb-iam-policy.png) | DynamoDB permissions |
| [04 – Lambda function](screenshots/04-lambda-function.png) | Lambda function configuration |
| [05 – Lambda CRUD test](screenshots/05-lambda-crud-test.png) | Lambda test evidence |
| [06 – API Gateway overview](screenshots/06-api-gateway-overview.png) | HTTP API overview before deletion |
| [07 – API Gateway routes](screenshots/07-api-gateway-routes.png) | Configured API routes |
| [08 – API POST and GET](screenshots/08-api-post-get.png) | Create and read API tests |
| [09 – API PUT and DELETE](screenshots/09-api-put-delete.png) | Update and delete API tests |
| [10 – Delete verification](screenshots/10-api-delete-verification.png) | Verification after deletion |
| [11 – CloudWatch logs](screenshots/11-cloudwatch-logs.png) | Lambda execution logs |
| [12 – Lambda metrics](screenshots/12-lambda-metrics.png) | Lambda monitoring metrics |

## Troubleshooting

See [Issues and Solutions](troubleshooting/issues-and-solutions.md) for problems encountered during implementation and how they were resolved.
