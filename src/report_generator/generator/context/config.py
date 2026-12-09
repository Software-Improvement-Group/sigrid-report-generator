#  Copyright Software Improvement Group
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.


import jwt

DEFAULT_BASE_URL = "https://sigrid-says.com"
BASE_ANALYSIS_RESULTS_ENDPOINT = "analysis-results/api/v1"

_bearer_token: str | None = None
_customer: str | None = None
_system: str | None = None
_period: tuple[str, str] | None = None
_rest_url: str = f"{DEFAULT_BASE_URL}/rest"


def _test_sigrid_token(token: str) -> None:
    if len(token) < 10 or token[0:2] != "ey":
        raise ValueError(
            "Invalid Sigrid token. A token is always longer than 10 characters and starts with 'ey'. You can obtain a token from sigrid-says.com."
        )

    # Only three-segment tokens have the JWT shape we can inspect offline; leave
    # anything else for the server to validate.
    if token.count(".") != 2:
        return

    try:
        jwt.decode(token, options={"verify_signature": False, "verify_exp": True})
        # DO NOT use anything from the output here, this is purely for an additional
        # offline validity check.
    except jwt.ExpiredSignatureError as e:
        raise ValueError(
            "Expired Sigrid token. This token's expiration date has passed. You can obtain a new token from sigrid-says.com."
        ) from e
    except jwt.DecodeError as e:
        raise ValueError(
            "Malformed Sigrid token. The token appears corrupted (a character may have been dropped when copying). Copy the full token from sigrid-says.com."
        ) from e


def set_context(
    bearer_token: str | None = None,
    customer: str | None = None,
    system: str | None = None,
    period: tuple[str, str] | None = None,
    base_url: str | None = None,
) -> None:
    """Set the context values. Only updates provided values. None values will be ignored (use reset_context instead)."""
    global _bearer_token, _customer, _system, _period, _rest_url

    if bearer_token is not None:
        _test_sigrid_token(bearer_token)
        _bearer_token = bearer_token

    if customer is not None:
        _customer = customer

    if system is not None:
        _system = system

    if period is not None:
        _period = period

    if base_url is not None:
        _rest_url = f"{base_url.rstrip('/')}/rest"


def reset_context() -> None:
    """Reset all context values to their defaults."""
    global _bearer_token, _customer, _system, _period, _rest_url
    _bearer_token = None
    _customer = None
    _system = None
    _period = None
    _rest_url = f"{DEFAULT_BASE_URL}/rest"


def get_customer() -> str:
    if _customer is None:
        raise ValueError("Customer not set. Call set_context() first.")
    return _customer


def get_system() -> str:
    if _system is None:
        raise ValueError("System not set. Call set_context() first.")
    return _system


def get_period() -> tuple[str, str]:
    if _period is None:
        raise Exception("Reporting period not defined")
    return _period


def _check_context() -> None:
    missing_values = []

    if _bearer_token is None:
        missing_values.append("_bearer_token")
    if _customer is None:
        missing_values.append("_customer")
    if _rest_url is None:
        missing_values.append("_rest_url")

    if missing_values:
        raise ValueError(
            f"Context must be set using set_context() before making API calls. "
            f"The following values are not set: {', '.join(missing_values)}"
        )
