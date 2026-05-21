# functions.py

import boto3
import subprocess
import json
import base64
import logging
from datetime import datetime


def configure_logging():

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    log_filename = f"secret_sync_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_filename),
            logging.StreamHandler()
        ]
    )
    logging.getLogger("boto3").setLevel(logging.WARNING)
    logging.getLogger("botocore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)

    logging.info("Starting Kubernetes Secret Sync")

    return log_filename

def get_aws_secrets_list(prefix):
    print("<<<<<<<<<< Getting AWS secret list <<<<<<<<<<")

    client = boto3.client("secretsmanager")

    secrets_list = []

    paginator = client.get_paginator("list_secrets")

    for page in paginator.paginate():
        for secret in page.get("SecretList", []):
            secret_name = secret.get("Name")

            if secret_name.startswith(prefix):
                secrets_list.append(secret_name)

    return secrets_list


def get_kubernetes_secrets(close_namespace):
    
    print(">>>>>> Getting Kubernetes secret list >>>>>>>")
    kubernetes_secrets = []

    namespaces_command = [
        "kubectl",
        "get",
        "namespaces",
        "-o",
        "json"
    ]

    namespaces_result = subprocess.run(
        namespaces_command,
        capture_output=True,
        text=True,
        check=True
    )

    namespaces_json = json.loads(namespaces_result.stdout)

    namespaces = [
        item["metadata"]["name"]
        for item in namespaces_json["items"]
    ]

    def getting_secrets(namespace):
        secrets_command = [
            "kubectl",
            "get",
            "secrets",
            "-n",
            namespace,
            "-o",
            "json"
        ]

        secrets_result = subprocess.run(
            secrets_command,
            capture_output=True,
            text=True,
            check=True
        )

        secrets_json = json.loads(secrets_result.stdout)

        for secret in secrets_json.get("items", []):

            secret_name = secret["metadata"]["name"]

            kubernetes_secrets.append({
                "namespace": namespace,
                "secret_name": secret_name
            })
    if close_namespace == "":

        for namespace in namespaces:

            getting_secrets(namespace)
    
    else:
        getting_secrets(close_namespace)
            
            

    return kubernetes_secrets

def get_kubernetes_secret_values(secret_name, namespace):

    print("::: Getting Kubernetes Secret Key/values ::::")
    command = [
        "kubectl",
        "get",
        "secret",
        secret_name,
        "-n",
        namespace,
        "-o",
        "json"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    secret_json = json.loads(result.stdout)

    decoded_values = {}

    for key, value in secret_json.get("data", {}).items():
        decoded_values[key] = base64.b64decode(value).decode("utf-8")

    return decoded_values

def get_kubernetes_secret_metadata(secret_name, namespace):

    command = [
        "kubectl",
        "get",
        "secret",
        secret_name,
        "-n",
        namespace,
        "-o",
        "json"
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    secret_json = json.loads(result.stdout)

    metadata = {
        "name": secret_json["metadata"].get("name"),
        "namespace": secret_json["metadata"].get("namespace"),
        "type": secret_json.get("type"),
        "creation_timestamp": secret_json["metadata"].get("creationTimestamp"),
        "labels": secret_json["metadata"].get("labels", {}),
        "annotations": secret_json["metadata"].get("annotations", {}),
        "uid": secret_json["metadata"].get("uid"),
        "resource_version": secret_json["metadata"].get("resourceVersion")
    }

    return metadata


def create_aws_secret(secret_name, secret_values, region):
    print(">>> Creating secret on AWS Secret manager >>>>")

    client = boto3.client(
        "secretsmanager",
        region_name=region
    )

    # client.create_secret(
    #     Name=secret_name,
    #     SecretString=json.dumps(secret_values)
    # )
    client.create_secret(
        Name=secret_name,
        SecretString=json.dumps(
            secret_values,
            ensure_ascii=False
        )
    )

    print(f"[CREATED] {secret_name}")


def update_aws_secret(secret_name, secret_values, region):

    print(">>> Updating secret on AWS Secret manager >>>")
    client = boto3.client(
        "secretsmanager",
        region_name=region
    )

    current_secret = client.get_secret_value(
        SecretId=secret_name
    )

    current_secret_values = json.loads(
        current_secret["SecretString"]
    )

    for key, value in secret_values.items():
        current_secret_values[key] = value

    # client.update_secret(
    #     SecretId=secret_name,
    #     SecretString=json.dumps(current_secret_values)
    # )
    client.update_secret(
        SecretId=secret_name,
        SecretString=json.dumps(
            current_secret_values,
            ensure_ascii=False
        )
    )

    print(f"[UPDATED] {secret_name}")


def compare_lists(list1, list2):

    print(">>>>>>>>>>> Comparing final lists <<<<<<<<<<<")

    unique_list1 = [item for item in list1 if item not in list2]
    unique_list2 = [item for item in list2 if item not in list1]

    return unique_list1, unique_list2

def should_skip_secret(secret_name, EXCEPTION_LIST):
    return any(
        exception in secret_name
        for exception in EXCEPTION_LIST
    )