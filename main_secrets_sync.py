import json
import logging

from functions import (
    get_aws_secrets_list,
    get_kubernetes_secrets,
    compare_lists,
    get_kubernetes_secret_values,
    create_aws_secret,
    configure_logging,
    update_aws_secret,
    should_skip_secret
)

EXCEPTION_LIST = ["sh.helm.release."]
aws_region = "sa-east-1"
kubernetes_namespace = "ns-teste-secret"
prefix = "gke-gringo-staging"
close_namespace = "ns-teste-secret"

log_file = configure_logging()
logging.info(f"Settings:")
logging.info(f"AWS REGION: {aws_region}")
logging.info(f"KUBERNETES NAMESPACE: {kubernetes_namespace}")
logging.info(f"PREFIX: {prefix}")

def main():
    updated_count = 0
    created_count = 0
    exception_count = 0
    aws_secrets_list = get_aws_secrets_list(prefix)
    kubernetes_secrets = get_kubernetes_secrets(close_namespace)

    logging.info(f"Initializing the script...")
    with open("kubernetes_secrets.json", "w", encoding="utf-8") as file:
        json.dump(kubernetes_secrets, file, indent=4)

    synced_secret_list = []

    for secret in kubernetes_secrets:
        
        namespace = secret["namespace"]
        secret_name = secret["secret_name"]

        if should_skip_secret(secret_name, EXCEPTION_LIST):
            print(f"[SKIPPED] {secret_name}")
            exception_count = exception_count + 1
            continue

        print(f"[PROCESSING] {secret_name}")

        logging.info(f"Checking if the namespace is the same from Kubernetes")
        logging.info(f"Namespace: {namespace} | Secret Name: {secret_name}")
        if namespace == kubernetes_namespace:

            kubernetes_secret_name = (
                f"{prefix}/{namespace}/{secret_name}"
            )

            kubernetes_secret_values = (get_kubernetes_secret_values(secret_name, namespace))
            # print(kubernetes_secret_values)

            logging.info(f"Checking if the secrets is on the AWS Secret Manager")
            if kubernetes_secret_name in aws_secrets_list:

                logging.info(
                    f"Updating on AWS: "
                    f"{kubernetes_secret_name}"
                )

                try:
                    logging.info('Trying to update "{kubernetes_secret_name}" on the AWS Secret Manager')
                    update_aws_secret(kubernetes_secret_name, kubernetes_secret_values, aws_region)
                    updated_count = updated_count + 1

                except Exception as erro:
                    logging.error('Error while trying to update "{kubernetes_secret_name}" on the AWS Secret Manager')
                    logging.error(erro)

            else:

                logging.info(
                    f"Creating on AWS: "
                    f"{kubernetes_secret_name}"
                )

                try:
                    logging.info('Trying to CREATE "{kubernetes_secret_name}" on the AWS Secret Manager')
                    create_aws_secret(kubernetes_secret_name, kubernetes_secret_values, aws_region)
                    created_count = created_count + 1
                except Exception as erro:
                    logging.error('Error while trying to create "{kubernetes_secret_name}" on the AWS Secret Manager')
                    logging.error(erro)

            synced_secret_list.append(kubernetes_secret_name)

    aws_secrets_list_uniq, synced_secret_list_uniq = (compare_lists(aws_secrets_list, synced_secret_list))

    logging.info("Checking for missing secrets...")
    if aws_secrets_list_uniq != []:
        logging.info("<<< AWS secrets missing on Kubernetes:")
        for secret in aws_secrets_list_uniq:
            logging.info(secret)

    if synced_secret_list_uniq != []:
        logging.info(">>> Kubernetes secrets missing on AWS:")
        for secret in synced_secret_list_uniq:
            logging.info(secret)

    logging.info(f"Updated {updated_count} secrets.")
    logging.info(f"Created {created_count} secrets.")
    logging.info(f"Skipped {exception_count} secrets.")

if __name__ == "__main__":
    main()