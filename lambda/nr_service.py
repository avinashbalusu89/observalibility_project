import logging
from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger()

GRAPHQL_ENDPOINT = "https://api.newrelic.com/graphql"


def _session_with_retries(api_key: str) -> requests.Session:
    session = requests.Session()

    retry_strategy = Retry(
        total=3,
        backoff_factor=0.4,
        status_forcelist=[429, 500, 502, 503, 504],
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("https://", adapter)

    session.headers.update(
        {
            "API-Key": api_key,
            "Content-Type": "application/json",
        }
    )

    return session


class NRPolicyService:
    def __init__(self, api_key: str) -> None:
        self._client = _session_with_retries(api_key)

    def _run_query(
        self,
        query: str,
        variables: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        response = self._client.post(
            GRAPHQL_ENDPOINT,
            json={"query": query, "variables": variables},
            timeout=10,
        )

        if response.status_code != 200:
            logger.error(
                "nr_api_failure status=%s body=%s",
                response.status_code,
                response.text,
            )
            response.raise_for_status()

        return response.json()

    def policy_present(self, account_id: int, policy_name: str) -> bool:
        query = """
        query($accountId: Int!, $name: String!) {
          actor {
            account(id: $accountId) {
              alerts {
                policiesSearch(searchCriteria: {name: $name}) {
                  policies { id }
                }
              }
            }
          }
        }
        """

        payload = self._run_query(
            query,
            {"accountId": account_id, "name": policy_name},
        )

        policies = (
            payload.get("data", {})
            .get("actor", {})
            .get("account", {})
            .get("alerts", {})
            .get("policiesSearch", {})
            .get("policies", [])
        )

        return bool(policies)

    def create_policy(self, account_id: int, policy_name: str) -> None:
        mutation = """
        mutation CreatePolicy($accountId: Int!, $name: String!) {
          alertsPolicyCreate(accountId: $accountId, policy: {name: $name}) {
            id
          }
        }
        """

        self._run_query(
            mutation,
            {"accountId": account_id, "name": policy_name},
        )