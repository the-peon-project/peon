import hmac
import logging
import os


def authorized(headers):
    """Check the caller's X-Api-Key against the configured API key.

    F3: fail closed -- there is NO hardcoded fallback key. If the server has no
    API_KEY configured, or the request carries no key, the call is rejected.
    Comparison uses hmac.compare_digest to avoid timing side channels, and the
    supplied key is never written to the logs.
    """
    api_key = os.environ.get("API_KEY")
    auth = headers.get("X-Api-Key")
    if not api_key or not auth:
        logging.error("Failed Authorization for API call: missing API key (server not configured or client did not provide one).")
        return False
    if hmac.compare_digest(api_key, auth):
        return True
    logging.error("Failed Authorization for API call: invalid API key provided.")
    return False
