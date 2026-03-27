import json
import logging
import os
from typing import Any, Dict

from aws_inventory import fetch_instance_app_tag, collect_all_app_tags
from nr_service import NRPolicyService

logger = logging.getLogger()
logger.setLevel(logging.INFO)

NR_API_KEY = os.environ["NEW_RELIC_API_KEY"]
NR_ACCOUNT = int(os.environ["NEW_RELIC_ACCOUNT_ID"])


def process_ec2_event(event: Dict[str, Any]) -> None:
    instance_id = event["detail"]["instance-id"]

    app_name = fetch_instance_app_tag(instance_id)

    if not app_name:
        logger.info("skip_instance_without_tag id=%s", instance_id)
        return

    service = NRPolicyService(NR_API_KEY)

    if service.policy_present(NR_ACCOUNT, app_name):
        logger.info("policy_already_exists app=%s", app_name)
        return

    service.create_policy(NR_ACCOUNT, app_name)

    logger.info("policy_created app=%s", app_name)


def reconcile_inventory() -> None:
    service = NRPolicyService(NR_API_KEY)

    applications = collect_all_app_tags()

    for app in applications:
        if not service.policy_present(NR_ACCOUNT, app):
            service.create_policy(NR_ACCOUNT, app)
            logger.info("policy_created app=%s", app)


def handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    logger.info("incoming_event=%s", json.dumps(event))

    # Scheduled invocation (no EventBridge metadata)
    if "source" not in event:
        reconcile_inventory()
        return {"result": "reconciled"}

    # EC2 event path
    process_ec2_event(event)

    return {"result": "processed"}