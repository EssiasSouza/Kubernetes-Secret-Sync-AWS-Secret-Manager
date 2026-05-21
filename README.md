# Kubernetes Secrets Sync to AWS Secrets Manager

## Overview

This project synchronizes Kubernetes Secrets with AWS Secrets Manager.

The script:

* Reads Kubernetes Secrets using `kubectl`
* Retrieves existing secrets from AWS Secrets Manager
* Creates missing secrets on AWS
* Updates existing secrets on AWS
* Compares both environments
* Generates execution logs
* Skips secrets based on exception rules

This solution is useful for:

* Kubernetes backup strategies
* Secret centralization
* Disaster recovery
* Multi-environment synchronization
* Cloud migration scenarios

---

# Project Structure

```text
.
├── main.py
├── functions.py
├── secrets.json
├── secret_sync_<timestamp>.log
```

---

# Requirements

## Python Version

* Python 3.9+

## Python Libraries

Install dependencies:

```bash
pip install boto3
```

---

# Required Tools

The following tools must be installed and configured:

## Kubernetes CLI

```bash
kubectl
```

Verify:

```bash
kubectl get namespaces
```

## AWS Credentials

The script uses `boto3`, so AWS credentials must already be configured.

Example:

```bash
aws configure
```

Required permissions:

* `secretsmanager:ListSecrets`
* `secretsmanager:GetSecretValue`
* `secretsmanager:CreateSecret`
* `secretsmanager:UpdateSecret`

---

# Configuration

Edit the variables in `main.py`.

## AWS Region

```python
aws_region = "sa-east-1"
```

## Kubernetes Namespace

Specific namespace:

```python
kubernetes_namespace = "ns-test"
```

## Prefix

Used to organize secrets on AWS:

```python
prefix = "cluster-x"
```

Generated secret format:

```text
cluster-x/ns-test/my-secret
```

## Namespace Filter

To scan all namespaces:

```python
close_namespace = ""
```

To scan only one namespace:

```python
close_namespace = "ns-test"
```

## Exception List

Secrets containing these patterns will be ignored:

```python
EXCEPTION_LIST = ["sh.helm.release."]
```

---

# How It Works

## 1. Get AWS Secrets

The function:

```python
get_aws_secrets_list()
```

Retrieves all AWS Secrets Manager secrets matching the configured prefix.

---

## 2. Get Kubernetes Secrets

The function:

```python
get_kubernetes_secrets()
```

Uses:

```bash
kubectl get secrets
```

to collect secrets from Kubernetes namespaces.

---

## 3. Read Secret Values

The function:

```python
get_kubernetes_secret_values()
```

* Reads Kubernetes Secret data
* Decodes Base64 values
* Converts them into a Python dictionary

Example:

```json
{
  "username": "admin",
  "password": "123456"
}
```

---

# AWS Secret Creation

If the secret does not exist in AWS:

```python
create_aws_secret()
```

creates it automatically.

---

# AWS Secret Update

If the secret already exists:

```python
update_aws_secret()
```

updates only the keys provided by Kubernetes.

Existing keys are preserved.

---

# Logging

Logs are automatically generated with timestamps:

```text
secret_sync_20260521_103000.log
```

Log format:

```text
2026-05-21 10:30:00 | INFO | Starting Kubernetes Secret Sync
```

The script logs:

* Created secrets
* Updated secrets
* Skipped secrets
* Missing secrets
* Errors

---

# Output Files

## secrets.json

Stores discovered Kubernetes Secrets:

```json
[
    {
        "namespace": "ns-test",
        "secret_name": "my-secret"
    }
]
```

---

# Execution

Run the script:

```bash
python main.py
```

---

# Example Workflow

## Kubernetes Secret

```bash
kubectl create secret generic app-secret \
  --from-literal=username=admin \
  --from-literal=password=123456 \
  -n ns-test
```

## Generated AWS Secret

```text
cluster-x/ns-test/app-secret
```

---

# Secret Comparison

The function:

```python
compare_lists()
```

compares:

* AWS Secrets
* Kubernetes Secrets

and identifies:

* Secrets missing on Kubernetes
* Secrets missing on AWS

---

# Metadata Support

The function:

```python
get_kubernetes_secret_metadata()
```

collects:

* Labels
* Annotations
* UID
* Resource version
* Creation timestamp
* Secret type

This can be useful for future auditing or advanced synchronization features.

---

# Skip Rules

The function:

```python
should_skip_secret()
```

ignores secrets matching configured patterns.

Example:

```python
EXCEPTION_LIST = ["sh.helm.release."]
```

Useful to ignore:

* Helm release secrets
* Temporary secrets
* Internal Kubernetes objects

---

# Example Log Output

```text
[PROCESSING] app-secret
[UPDATED] cluster-x/ns-test/app-secret
[SKIPPED] sh.helm.release.v1.test
```

---

# Security Recommendations

* Use IAM Roles instead of static credentials whenever possible
* Restrict AWS Secrets Manager permissions
* Avoid exporting production secrets unnecessarily
* Protect generated log files
* Consider encrypting local outputs like `secrets.json`

---

# Future Improvements

Possible enhancements:

* Delete secrets removed from Kubernetes
* Multi-threaded synchronization
* Secret versioning
* Dry-run mode
* Namespace include/exclude filters
* Secret metadata synchronization
* Support for External Secrets Operator
* Automatic retry mechanism
* Kubernetes in-cluster execution

---

# Technologies Used

* Python
* boto3
* kubectl
* AWS Secrets Manager
* Kubernetes

---

# License

This project is provided as-is for educational and operational purposes.
