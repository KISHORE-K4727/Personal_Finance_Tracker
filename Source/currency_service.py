import os
import time
import requests
from dotenv import load_dotenv
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Load variables from .env
load_dotenv()

CACHE_TTL_SECONDS = 3600  # 1 hour
_rate_cache = {
    "rate": None,
    "timestamp": 0.0,
    "source": None,
}

def _create_retry_session() -> requests.Session:
    """Create a requests.Session with automatic retries on transient HTTP failures."""
    session = requests.Session()
    retries = Retry(
        total=3,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

def get_inr_to_usd_rate() -> dict:
    """Fetch live INR -> USD exchange rate using EXCHANGE_API_KEY and cache for 1 hour."""
    now = time.time()

    # Return cached rate if within 1 hour
    if _rate_cache["rate"] is not None and (now - _rate_cache["timestamp"]) < CACHE_TTL_SECONDS:
        return {
            "rate": _rate_cache["rate"],
            "cached": True,
            "source": _rate_cache["source"],
        }

    api_key = os.getenv("EXCHANGE_API_KEY")
    if not api_key:
        raise RuntimeError("EXCHANGE_API_KEY is missing from your .env file.")

    session = _create_retry_session()

    try:
        url = "https://api.exchangerate.host/live"
        params = {
            "access_key": api_key,
            "source": "INR",
            "currencies": "USD",
        }
        response = session.get(url, params=params, timeout=5)
        response.raise_for_status()
        data = response.json()

        # Verify API response succeeded
        if not data.get("success", False):
            error_msg = data.get("error", {}).get("info", "API returned an error")
            raise ValueError(f"exchangerate.host error: {error_msg}")

        rate = float(data["quotes"]["INRUSD"])

        # Save to 1-hour cache
        _rate_cache["rate"] = rate
        _rate_cache["timestamp"] = now
        _rate_cache["source"] = "exchangerate.host"

        return {"rate": rate, "cached": False, "source": "exchangerate.host"}

    except Exception as e:
        print(f"Exchange rate API warning: {e}")
        fallback_rate = _rate_cache["rate"] or 0.0118
        return {"rate": fallback_rate, "cached": True, "source": "fallback"}
