# Kubernetes Secrets Sync to AWS Secrets Manager

## Overview

This project synchronizes Kubernetes Secrets with AWS Secrets Manager.

The script:

* Reads all Kubernetes Secrets from the cluster
* Filters Secrets by namespace
* Ignores Secrets based on an exception list
* Creates missing Secrets in AWS Secrets Manager
* Updates existing Secrets in AWS Secrets Manager
* Compares Kubernetes and AWS Secrets after synchronization
* Generates detailed logs for auditing and troubleshooting

The synchronization is based on the following naming structure:

```
<prefix>/<namespace>/<secret_name>
```

Example:

```
develop-envi/ns-test/my-secret
```

---

# Project Structure

```
.
├── main.py
├── functions.py
├── secrets.json
├── secret_sync_YYYYMMDD_HHMMSS.log
└── README.md
```

---

# Requirements

## Python Version

* Python 3.9+

## Python Libraries

Install the dependencies:

```
pip install boto3
```

## System Requirements

The following tools must be installed and configured:

* kubectl
* AWS CLI

---

# Required Permissions

## Kubernetes Permissions

The user/service account running the script must have permission to:

* List namespaces
* List secrets
* Read secret values

Example required actions:

```
get
list
watch
```

For:

```
namespaces
secrets
```

---

## AWS Permissions

The AWS IAM identity must have permissions for:

```
{
  "Effect": "Allow",
  "Action": [
    "secretsmanager:ListSecrets",
    "secretsmanager:GetSecretValue",
    "secretsmanager:CreateSecret",
    "secretsmanager:UpdateSecret"
  ],
  "Resource": "*"
}
```

---

# Configuration

Edit the variables in `main.py`:

```
EXCEPTION_LIST = ["sh.helm.release."]
aws_region = "sa-east-1"
kubernetes_namespace = "ns-test"
prefix = "develop-envi"
```

## Parameters

| Variable               | Description                        |
| ---------------------- | ---------------------------------- |
| `EXCEPTION_LIST`       | Secrets that should be ignored     |
| `aws_region`           | AWS region used by Secrets Manager |
| `kubernetes_namespace` | Namespace to synchronize           |
| `prefix`               | Prefix used in AWS Secret names    |

---

# How It Works

## Step 1 - List AWS Secrets

The script retrieves all AWS Secrets Manager secrets using pagination.

Function:

```
get_aws_secrets_list()
```

---

## Step 2 - List Kubernetes Secrets

The script:

1. Lists all namespaces
2. Reads all Secrets from each namespace
3. Stores them temporarily in `secrets.json`

Function:

```
get_kubernetes_secrets()
```

---

## Step 3 - Filter Secrets

The script ignores Secrets matching entries from:

```
EXCEPTION_LIST
```

Example:

```
sh.helm.release.
```

---

## Step 4 - Read Secret Values

The script:

* Retrieves Secret data from Kubernetes
* Decodes Base64 values
* Converts the Secret into JSON format

Function:

```
get_kubernetes_secret_values()
```

Example result:

```
{
  "username": "admin",
  "password": "mypassword"
}
```

---

## Step 5 - Synchronize with AWS

### If the Secret already exists:

```
update_aws_secret()
```

The script:

* Reads the current AWS Secret
* Merges new values
* Updates the Secret

### If the Secret does not exist:

```
create_aws_secret()
```

The script creates a new Secret in AWS Secrets Manager.

---

## Step 6 - Compare Final Results

The script compares:

* Secrets existing only in AWS
* Secrets existing only in Kubernetes

Function:

```
compare_lists()
```

---

# Logging

The script automatically generates timestamped log files:

Example:

```
secret_sync_20260521_104500.log
```

The logs include:

* Created Secrets
* Updated Secrets
* Skipped Secrets
* Errors
* Missing Secrets

---

# Running the Script

## Configure Kubernetes Access

Example:

```
kubectl config current-context
```

---

## Configure AWS Credentials

Example:

```
aws configure
```

Or use environment variables:

```
export AWS_ACCESS_KEY_ID=YOUR_KEY
export AWS_SECRET_ACCESS_KEY=YOUR_SECRET
export AWS_DEFAULT_REGION=sa-east-1
```

---

## Execute

```
python3 main.py
```

---

# Example Output

```
[PROCESSING] my-secret
>>> Updating secret on AWS Secret manager >>>
[UPDATED] develop-envi/ns-test/my-secret
```

---

# Security Considerations

* Kubernetes Secret values are decoded during processing
* Avoid storing generated logs in insecure locations
* Use least privilege permissions for AWS IAM
* Restrict Kubernetes RBAC permissions
* Protect local execution environments

---

# Current Limitations

* Synchronization is one-way:

  Kubernetes → AWS Secrets Manager

* The script does not delete Secrets from AWS

* The script processes all namespaces before filtering

* Secret versions are not tracked

* No parallel processing

---

# Suggested Improvements

## Performance

* Filter namespace directly in Kubernetes queries
* Add multithreading
* Reduce API calls

## Security

* Encrypt local files
* Mask sensitive values in logs

## Features

* Bidirectional synchronization
* Secret deletion support
* Dry-run mode
* YAML configuration file
* Namespace include/exclude filters
* Retry mechanism
* Metrics and monitoring

---

# Troubleshooting

## Kubernetes Access Error

Check:

```
kubectl get namespaces
```

---

## AWS Authentication Error

Check:

```
aws sts get-caller-identity
```

---

## Verify Secrets

### Kubernetes

```
kubectl get secrets -n ns-test
```

### AWS

```
aws secretsmanager list-secrets --region sa-east-1
```

---

# License

This project is provided as-is for educational and operational purposes.
