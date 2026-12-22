# API Test Cases – Project 03

## Test environment

- API: `employee-management-http-api`
- Stage: `$default`
- Integration: `employee-management-api` (AWS Lambda)
- Database: DynamoDB table `employees`
- Client used: Windows PowerShell on a local computer
- Region: `us-east-1`

Use the API Gateway invoke URL shown in the AWS Console. Do not commit credentials, secrets, or real personal data.

## Endpoint test summary

| Test | Method | Route | Expected result | Observed result |
|---|---|---|---|---|
| Create employee | POST | `/employees` | HTTP 201; employee object and generated ID returned | Passed |
| List employees | GET | `/employees` | HTTP 200; employee list returned | Passed |
| Get employee by ID | GET | `/employees/{id}` | HTTP 200; matching employee returned | Passed |
| Update employee | PUT | `/employees/{id}` | HTTP 200; update confirmation returned | Passed |
| Delete employee | DELETE | `/employees/{id}` | HTTP 200; deletion confirmation returned | Passed |
| Verify deletion | GET | `/employees/{deleted-id}` | HTTP 404; `Employee not found` | Passed |

## PowerShell examples

Set the base URL to the Invoke URL displayed for the API's `$default` stage:

```powershell
$baseUrl = "https://YOUR_API_ID.execute-api.us-east-1.amazonaws.com"
```

### 1. Create employee

```powershell
$body = @{
    name = "Amit"
    department = "DevOps"
    email = "amit@example.com"
} | ConvertTo-Json

$result = Invoke-RestMethod `
  -Uri "$baseUrl/employees" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body

$result
$employeeId = $result.employee.employeeId
```

Observed: employee was created successfully. The API generated a UUID employee ID.

### 2. List employees

```powershell
Invoke-RestMethod `
  -Uri "$baseUrl/employees" `
  -Method GET
```

Observed: HTTP 200 response containing the employee list.

### 3. Get employee by ID

```powershell
Invoke-RestMethod `
  -Uri "$baseUrl/employees/$employeeId" `
  -Method GET
```

Observed: HTTP 200 response containing the requested employee's attributes.

### 4. Update employee

```powershell
$body = @{
    name = "Amit"
    department = "Cloud & DevOps"
    email = "amit@example.com"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "$baseUrl/employees/$employeeId" `
  -Method PUT `
  -ContentType "application/json" `
  -Body $body
```

Observed: update confirmation returned. A follow-up GET confirmed the updated department value.

### 5. Delete employee

```powershell
Invoke-RestMethod `
  -Uri "$baseUrl/employees/$employeeId" `
  -Method DELETE
```

Observed: `Employee deleted successfully` returned.

### 6. Verify deleted employee

```powershell
try {
    Invoke-RestMethod `
      -Uri "$baseUrl/employees/$employeeId" `
      -Method GET
}
catch {
    $_.ErrorDetails.Message
}
```

Observed: API returned HTTP 404 with `Employee not found`. PowerShell's `Invoke-RestMethod` displays non-2xx HTTP responses as errors; the 404 was the expected API result.

## Notes

- The five CRUD operations were also tested directly in the Lambda console before API Gateway integration.
- The API uses an unauthenticated configuration during this learning exercise. Do not expose the invoke URL publicly or use this configuration for production.
- The test records used example employee data. Avoid using real employee personal information in screenshots or repository content.
