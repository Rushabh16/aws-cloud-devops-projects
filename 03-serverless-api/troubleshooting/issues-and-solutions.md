# Troubleshooting – Project 03 Serverless Employee API

This document records issues encountered while building and testing the Lambda + DynamoDB CRUD API and the fixes applied.

## 1. Lambda Python syntax error during deployment

**Symptom**

Lambda test returned `Runtime.UserCodeSyntaxError` and identified an invalid import statement near the top of `lambda_function.py`.

**Cause**

Python import syntax was written incorrectly.

**Fix**

Use valid import statements:

```python
from datetime import datetime, timezone
from decimal import Decimal
```

Save and deploy the updated Lambda code, then rerun the test event.

## 2. DynamoDB PutItem validation error – missing key

**Symptom**

The Lambda log reported a DynamoDB `ValidationException` indicating a required key value was missing from the item.

**Investigation**

The table's key schema was printed in the Lambda logs. The table was intended to use `employeeId` as its partition key. The item sent to `put_item` must contain that exact key attribute.

**Fix / verification**

- Confirm the DynamoDB table partition key is `employeeId` with type String.
- If a sort key is configured, every item must also include that exact sort-key attribute. For this project, the intended design is a partition key only and no sort key.
- Ensure the item passed to `table.put_item(Item=item)` contains `employeeId`.

Example:

```python
item = {
    "employeeId": employee_id,
    "name": data["name"],
    "department": data["department"],
    "email": data["email"]
}
```

## 3. AccessDeniedException for DynamoDB DescribeTable

**Symptom**

Lambda successfully reached the code that created/logged the employee item, but the log then showed an `AccessDeniedException` for `dynamodb:DescribeTable` on the `employees` table.

**Cause**

The Lambda execution role did not allow the `DescribeTable` action required by the code's table key-schema diagnostic call.

**Fix**

Update the Lambda execution role's identity-based policy to allow `dynamodb:DescribeTable` on the specific table ARN. Keep permissions scoped to the project table rather than using `Resource: "*"`.

The project role also needs the DynamoDB data-plane actions used by the function, such as `PutItem`, `GetItem`, `Scan`, `UpdateItem`, and `DeleteItem`.

## 4. Boto3 DeleteItem parameter capitalization

**Symptom**

Lambda returned a parameter validation error:

```text
Unknown parameter in input: "returnValues"
```

**Cause**

Boto3 operation parameters are case-sensitive. The correct parameter name is `ReturnValues`, not `returnValues`.

**Fix**

```python
result = table.delete_item(
    Key={"employeeId": employee_id},
    ReturnValues="ALL_OLD"
)
```

The function checks whether the response contains `Attributes` to determine whether an item was deleted.

## 5. PowerShell displays the expected HTTP 404 in red

**Symptom**

After deleting an employee, a GET-by-ID request returned an error display in PowerShell:

```text
{"message": "Employee not found"}
```

**Cause**

PowerShell's `Invoke-RestMethod` treats non-2xx HTTP responses, including HTTP 404, as exceptions.

**Interpretation**

For the verification request made after a successful delete, HTTP 404 with `Employee not found` is the expected result. It confirms that the deleted record can no longer be retrieved.

To inspect the response body without treating it as an unexpected application failure, use a `try/catch` block:

```powershell
try {
    Invoke-RestMethod -Uri "$baseUrl/employees/$employeeId" -Method GET
}
catch {
    $_.ErrorDetails.Message
}
```

## 6. Lambda metrics initially showed no data

**Symptom**

The Lambda Monitor page initially displayed `No data available` for invocations, duration, errors, and other metrics.

**Cause**

The selected dashboard time range did not include the earlier test invocations.

**Fix**

Change the monitoring time range to include the period when tests were run. Metrics then appeared for the selected last-12-hours period.

Observed during project testing: 22 invocations, 0 errors, 100% success rate, 0 throttles, and maximum concurrency of 1. These are point-in-time observations, not permanent guarantees.

## 7. Security review – API routes have no authorizer

**Observation**

The API Gateway Authorization page showed no custom authorizer attached to the five routes. The built-in IAM authorizer was available but was not attached.

**Impact**

The HTTP API was publicly callable without authentication while it remained deployed.

**Action / recommendation**

- Do not publish or share the invoke URL publicly.
- Do not treat the unauthenticated API as production-ready.
- Add an appropriate authorizer and test authorized and unauthorized requests before any production use.
- For this learning project, record the limitation and delete the API during final AWS cleanup if it is no longer needed.

## Final validation

All five CRUD routes were successfully exercised through the API Gateway invoke URL using local Windows PowerShell:

- POST `/employees`
- GET `/employees`
- GET `/employees/{id}`
- PUT `/employees/{id}`
- DELETE `/employees/{id}`

A GET request after deletion returned HTTP 404 with `Employee not found`, as expected.
