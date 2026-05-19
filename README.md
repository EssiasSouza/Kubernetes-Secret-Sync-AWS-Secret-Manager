# Kubernetes Secrets Sync to AWS Secrets Manager

## Overview

This project synchronizes Kubernetes Secrets with AWS Secrets Manager.

The script:

* Reads Kubernetes secrets from a target namespace
* Checks whether secrets already exist in AWS Secrets Manager
* Creates missing secrets in AWS
* Updates existing AWS secrets
* Generates logs for all operations
* Compares final synchronization results
* Exports Kubernetes secret inventory to JSON

---

# Project Structure

```text id="d7apyo"
.
├── main_secrets_sync.py
├── functions.py
├── secrets.json
├── secret_sync_YYYYMMDD_HHMMSS.log
└── README.md
```

---

# Requirements

## Python

* Python 3.9+

---

# Python Dependencies

Install required libraries:

```
pip install boto3
```

---

# Required Tools

The script requires:

* kubectl
* AWS CLI

---

# AWS Authentication

Configure your AWS credentials:

```
aws configure
```

Or using environment variables:

```
export AWS_ACCESS_KEY_ID=YOUR_ACCESS_KEY
export AWS_SECRET_ACCESS_KEY=YOUR_SECRET_KEY
export AWS_DEFAULT_REGION=sa-east-1
```

---

# Kubernetes Authentication

Your Kubernetes context must already be configured.

Validate access:

```
kubectl get namespaces
```

---

# Script Configuration

Inside `main_secrets_sync.py`:

```
aws_region = "sa-east-1"
kubernetes_namespace = "ns-secret-test"
prefix = "production-gke-env"
```

---

# Configuration Variables

| Variable             | Description                        |
| -------------------- | ---------------------------------- |
| aws_region           | AWS region                         |
| kubernetes_namespace | Namespace to synchronize           |
| prefix               | Prefix used in AWS Secrets Manager |

---

# AWS Secret Naming Convention

Secrets are created using this pattern:

```
<prefix>/<namespace>/<secret-name>
```

Example:

```
production-gke-env/ns-secret-test/backend-api
```

---

# Synchronization Flow

## 1. Read AWS Secrets

The script retrieves all AWS Secrets Manager secrets matching the configured prefix.

Example:

```
production-gke-env/ns-secret-test/backend-api
```

---

## 2. Read Kubernetes Secrets

The script retrieves:

* all namespaces
* all secrets from each namespace

The results are exported to:

```
secrets.json
```

---

## 3. Filter Namespace

Only secrets from the configured namespace are synchronized:

```
if namespace == kubernetes_namespace:
```

---

## 4. Retrieve Secret Values

The script retrieves Kubernetes secret values and decodes them from base64.

Kubernetes example:

```
data:
  username: YWRtaW4=
  password: MTIzNDU2
```

Decoded values:

```
{
  "username": "admin",
  "password": "123456"
}
```

---

## 5. Check AWS Secret Existence

The script checks whether the secret already exists in AWS:

```
if kubernetes_secret_name in aws_secrets_list:
```

---

## 6. Update Existing Secret

If the secret exists:

* the script updates the AWS secret
* existing keys are updated
* new keys are added

---

## 7. Create Missing Secret

If the secret does not exist:

* the script creates the secret in AWS Secrets Manager

---

## 8. Compare Final Lists

The script compares:

* AWS secrets
* synchronized Kubernetes secrets

Outputs:

### AWS secrets missing on Kubernetes

Secrets existing only in AWS.

### Kubernetes secrets missing on AWS

Secrets existing only in Kubernetes.

---

# Logging

The script uses Python logging.

Logs are:

* printed to console
* saved to a timestamped log file

Example log file:

```
secret_sync_20260519_200000.log
```

---

# Log Format

```
2026-05-19 20:00:01,442 | INFO | Updating on AWS: production-gke-env/ns-secret-test/backend-api
```

---

# Example Execution

Run the script:

```
python main_secrets_sync.py
```

---

# Example Output

```
2026-05-19 20:00:00,001 | INFO | Settings:
2026-05-19 20:00:00,002 | INFO | AWS REGION: sa-east-1
2026-05-19 20:00:00,003 | INFO | KUBERNETES NAMESPACE: ns-secret-test
2026-05-19 20:00:00,004 | INFO | PREFIX: production-gke-env
2026-05-19 20:00:01,110 | INFO | Initializing the script...
2026-05-19 20:00:03,522 | INFO | Updating on AWS: production-gke-env/ns-secret-test/backend-api
2026-05-19 20:00:03,891 | INFO | [UPDATED] production-gke-env/ns-secret-test/backend-api
```

---

# Required IAM Permissions

Example IAM policy:

```
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListSecrets",
      "Effect": "Allow",
      "Action": [
        "secretsmanager:ListSecrets"
      ],
      "Resource": "*"
    },
    {
      "Sid": "ManageSecrets",
      "Effect": "Allow",
      "Action": [
        "secretsmanager:GetSecretValue",
        "secretsmanager:PutSecretValue",
        "secretsmanager:DescribeSecret",
        "secretsmanager:ListSecretVersionIds",
        "secretsmanager:CreateSecret",
        "secretsmanager:UpdateSecret"
      ],
      "Resource": [
        "arn:aws:secretsmanager:sa-east-1:YOUR_ACCOUNT_ID:secret:production-gke-env*"
      ]
    }
  ]
}
```

---

# Available Functions

## get_aws_secrets_list(prefix)

Retrieve AWS secrets filtered by prefix.

---

## get_kubernetes_secrets()

Retrieve all Kubernetes secrets.

---

## get_kubernetes_secret_values(secret_name, namespace)

Retrieve and decode Kubernetes secret values.

---

## get_kubernetes_secret_metadata(secret_name, namespace)

Retrieve Kubernetes secret metadata.

---

## create_aws_secret(secret_name, secret_values, region)

Create a new AWS secret.

---

## update_aws_secret(secret_name, secret_values, region)

Update an existing AWS secret.

---

## compare_lists(list1, list2)

Compare two lists and return unique items.

---

## configure_logging()

Configure timestamped logging.

---

# Current Limitations

* Synchronizes only one namespace
* Does not delete orphan AWS secrets
* Does not synchronize annotations or labels
* Does not support parallel execution
* Does not implement retry logic

---

# Future Improvements

Possible future improvements:

* Multi-namespace synchronization
* Delete mode
* Dry-run mode
* Parallel processing
* Structured JSON logs
* Retry mechanism
* Metrics export
* Kubernetes watch mode
* External Secrets Operator integration

---

# Security Notes

* Kubernetes secrets are decoded locally
* Secret values are transferred to AWS Secrets Manager
* Protect:

  * kubeconfig access
  * AWS credentials
  * log files
  * generated JSON files

---

# Author
Essias Souza