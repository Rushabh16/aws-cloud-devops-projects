# Project 01: Static Website Hosting using AWS S3 and CloudFront

## 1. Project Overview

This project demonstrates how to host a static personal portfolio website using Amazon S3 and Amazon CloudFront.

The website is hosted in a private S3 bucket and distributed globally through CloudFront. Origin Access Control (OAC) is configured to allow CloudFront to securely access S3 objects without making the bucket publicly accessible.

**Project Status:** Deployed and validated  
**AWS Region:** US East (N. Virginia) — `us-east-1`

## 2. Architecture

### Architecture Diagram

```text
             User / Browser
                    |
                    | HTTPS Request
                    |
               CloudFront
                    |
                    | OAC Authentication
                    |
              Private S3 Bucket
                    |
              Static Website
             /       |       \
        index.html style.css script.js
```

### Request Flow

1. User accesses the website through the CloudFront distribution URL.
2. CloudFront receives the HTTPS request.
3. CloudFront uses Origin Access Control (OAC) to authenticate requests to S3.
4. S3 bucket policy permits access from the configured CloudFront distribution.
5. S3 returns the requested website objects.
6. CloudFront delivers the content to the user.

## 3. AWS Services Used

| AWS Service | Purpose |
|---|---|
| Amazon S3 | Stores static website files |
| Amazon CloudFront | Content delivery and HTTPS |
| Origin Access Control | Secures CloudFront-to-S3 access |
| AWS IAM / S3 Bucket Policy | Controls resource permissions |

### Services Not Used

- Route 53: No custom domain was required.
- ACM custom certificate: CloudFront's default certificate was used.
- EC2: No server infrastructure was required.
- Application Load Balancer: Not required for static hosting.

## 4. Implementation

### Step 1: Create S3 Bucket

Created an S3 bucket in `us-east-1`.

Bucket name:

`rushabh-aws-static-portfolio-2026-093207963451-us-east-1-an`

Configuration:

- Object Ownership: ACLs disabled.
- Block Public Access: Enabled.
- Bucket Versioning: Disabled.
- Encryption: SSE-S3.

### Step 2: Upload Website Files

Uploaded the following files:

```text
index.html
style.css
script.js
```

The files contain the personal portfolio website, styling and JavaScript functionality.

### Step 3: Create CloudFront Distribution

Created a CloudFront distribution with the S3 bucket as its origin.

Configuration:

- Origin: Amazon S3 bucket.
- Origin Access: Origin Access Control (OAC).
- Signing behavior: Sign requests.
- Recommended S3 origin settings.
- Recommended S3 cache settings.
- Default root object: `index.html`.
- Viewer access: HTTPS through CloudFront's default domain.

### Step 4: Configure Origin Access Control

Enabled the recommended option:

Allow private S3 bucket access to CloudFront.

This configured CloudFront to access the private S3 bucket through OAC.

The S3 bucket remains private and does not require public access permissions.

### Step 5: Website Validation

Verified the following:

| Validation | Expected Result | Status |
|---|---|---|
| CloudFront website access | Website loads | Passed |
| HTTPS access | Secure connection | Passed |
| Direct S3 object access | 403 AccessDenied | Passed |
| S3 Block Public Access | Enabled | Passed |
| Default root object | index.html | Passed |

## 5. Security Implementation

The project follows a private-origin architecture.

Security controls:

- S3 Block Public Access enabled.
- S3 ACLs disabled.
- CloudFront Origin Access Control configured.
- S3 bucket access restricted through the CloudFront distribution policy.
- HTTPS used for visitor access.

### Security Validation

Direct access to the S3 object URL returned:

`403 AccessDenied`

Access through the CloudFront distribution successfully displayed the portfolio.

This confirms that anonymous direct S3 access is blocked while CloudFront can retrieve the website content.

## 6. Cost Optimization

The project was designed as a temporary learning environment.

| Service | Cost consideration |
|---|---|
| S3 | Small storage requirement |
| CloudFront | Usage-based delivery charges and applicable free allowances |
| Route 53 | Not used |
| ACM | No custom certificate required |

**Estimated project budget:** ₹100.

Actual charges depend on traffic, AWS account eligibility, applicable free allowances, data transfer and taxes. Actual billing should be verified in AWS Billing and Cost Explorer.

Cost optimization decisions:

- No EC2 instances.
- No NAT Gateway.
- No Application Load Balancer.
- No custom domain.
- Private S3 origin.
- Temporary deployment.

## 7. Cleanup Procedure

After the 2–3 day testing period:

1. Disable the CloudFront distribution.
2. Wait until the distribution configuration is deployed.
3. Delete the CloudFront distribution.
4. Empty the S3 bucket.
5. Delete the S3 bucket.
6. Verify that no unnecessary resources remain.
7. Review AWS Billing and Cost Explorer.

## 8. Key Learnings

- Hosting static websites using Amazon S3.
- Understanding CloudFront distributions and origins.
- Configuring Origin Access Control (OAC).
- Implementing private S3 bucket access.
- Understanding the difference between direct S3 access and CloudFront access.
- Configuring HTTPS using CloudFront's default domain.
- Understanding content delivery and caching.
- Applying AWS security and cost optimization practices.

## 9. Repository Structure

```text
01-static-website/
├── README.md
├── architecture/
├── screenshots/
└── source/
    ├── index.html
    ├── style.css
    └── script.js
```

## 10. Project Outcome

Successfully deployed a personal portfolio website using Amazon S3 and Amazon CloudFront.

The implementation uses a private S3 bucket with CloudFront Origin Access Control, providing secure content delivery without exposing S3 objects publicly.

**Deployment:** Completed  
**Security Validation:** Passed  
**Infrastructure Cleanup:** Pending
