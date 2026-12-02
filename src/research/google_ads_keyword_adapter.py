"""Google Ads Keyword Planner adapter for Module 03 (API v26, November 2026).

Uses first-party OAuth2 (google-auth), official REST API, *no scraping*.
Google Cloud project access to KeywordPlanIdeaService requires Basic/Standard.
Google's legacy developer-token access-level model was sunset in Sep 2026;
optional developer-token header is supported for backwards compatibility.

Caveats:
* The service returns paid-search planning ESTIMATES, not organic Google Trends.
* Canonical keywords include close variants: NEVER sum variant volumes.
* A volume observation does not prove product identity or device sales.
* Historical monthly estimates are revised and are NOT point-in-time vintages.
* Never persist tokens, OAuth client secrets, or auth headers as evidence.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Callable

import requests

SCOPE = "https://www.googleapis.com/auth/adwords"
DEFAULT_API_VERSION = "v26"
MONTHS = {name: i for i, name in enumerate((
    "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE",
    "JULY", "AUGUST", "SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER"), 1)}


class GoogleAdsConfigError(RuntimeError):
    pass


class GoogleAdsAPIError(RuntimeError):
    pass


def google_ads_env_ready(root: Path) -> dict[str, Any]:
    """Only return safe flags; never expose credentials or their actual contents."""
    try:
        from dotenv import load_dotenv
        load_dotenv(root / ".env", override=False)
    except ImportError:
        pass
    p = os.getenv("GOOGLE_ADS_TOKEN_PATH", "secrets/google_ads_user_token.json")
    path = Path(p)
    if not path.is_absolute():
        path = root / path
    customer = re.sub(r"\D", "", os.getenv("GOOGLE_ADS_CUSTOMER_ID", ""))
    return {
        "customer_id_configured": len(customer) == 10,
        "oauth_token_file_present": path.is_file(),
        "api_version": os.getenv("GOOGLE_ADS_API_VERSION", DEFAULT_API_VERSION),
        "required_access": "Basic or Standard (KeywordPlanIdeaService)",
        "oauth_scope": SCOPE,
    }


def setup_user_oauth(root: Path) -> Path:
    """Explicit local interactive bootstrap; run from trusted Jupyter/Windows host.

    Secrets are saved beneath the ignored secrets/ directory. Requires a Google
    OAuth Desktop client JSON downloaded by the user from Google Cloud Console.
    """
    try:
        from dotenv import load_dotenv
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as exc:
        raise GoogleAdsConfigError("Install google-auth-oauthlib and python-dotenv") from exc
    load_dotenv(root / ".env", override=False)
    client_path = Path(os.getenv("GOOGLE_ADS_OAUTH_CLIENT_JSON", "secrets/google_ads_oauth_client.json"))
    if not client_path.is_absolute():
        client_path = root / client_path
    if not client_path.is_file():
        raise GoogleAdsConfigError("Missing local OAuth Desktop client JSON under secrets/. Never put it on GitHub.")
    token_path = Path(os.getenv("GOOGLE_ADS_TOKEN_PATH", "secrets/google_ads_user_token.json"))
    if not token_path.is_absolute():
        token_path = root / token_path
    token_path.parent.mkdir(parents=True, exist_ok=True)
    flow = InstalledAppFlow.from_client_secrets_file(str(client_path), scopes=[SCOPE])
    credentials = flow.run_local_server(port=0, prompt="consent", access_type="offline", open_browser=True)
    if not credentials.refresh_token:
        raise GoogleAdsConfigError("No refresh token returned; review OAuth consent/app access")
    token_path.write_text(credentials.to_json(), encoding="utf-8")
    try:
        token_path.chmod(0o600)
    except OSError:
        pass  # Windows ACLs, not POSIX chmod, govern effective access.
    return token_path


def default_access_token(root: Path) -> str:
    """Refresh local OAuth file; do not log or return the credential object."""
    try:
        from dotenv import load_dotenv
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
    except ImportError as exc:
        raise GoogleAdsConfigError("Run: %pip install google-auth google-auth-oauthlib python-dotenv") from exc
    load_dotenv(root / ".env", override=False)
    token_path = Path(os.getenv("GOOGLE_ADS_TOKEN_PATH", "secrets/google_ads_user_token.json"))
    if not token_path.is_absolute():
        token_path = root / token_path
    if not token_path.is_file():
        raise GoogleAdsConfigError("Local OAuth token file missing. Run setup_user_oauth once.")
    credentials = Credentials.from_authorized_user_file(str(token_path), scopes=[SCOPE])
    if not credentials.valid:
        if not credentials.refresh_token:
            raise GoogleAdsConfigError("OAuth credentials expired with no refresh token. Re-run setup.")
        credentials.refresh(Request())
        token_path.write_text(credentials.to_json(), encoding="utf-8")
    if not credentials.token:
        raise GoogleAdsConfigError("OAuth could not provide an access token")
    return credentials.token


def safe_number(x: Any) -> int | None:
    try:
        return int(x) if x is not None else None
    except (ValueError, TypeError):
        return None


def parse_google_ads_ideas(payload: dict[str, Any], retrieved_at: str) -> tuple[list[dict],list[dict],list[dict]]:
    """Preserve canonical & variants separately. No volume double counting.

    Returned rows: canonical observations, links to close variants, monthly rows.
    """
    observations: list[dict] = []
    variants: list[dict] = []
    monthly: list[dict] = []
    for r in payload.get("results", []):
        canonical = str(r.get("text") or "").strip()
        if not canonical:
            continue
        m = r.get("keywordIdeaMetrics") or {}
        avg = safe_number(m.get("avgMonthlySearches"))
        observations.append({
            "query": canonical,
            "source": "google_ads_keyword_ideas",
            "retrieved_at": retrieved_at,
            "search_volume_estimate": avg,
            "monthly_searches": m.get("monthlySearchVolumes") or [],
            "unit": "estimated_avg_monthly_searches_including_close_variants",
            "provider_method": "GenerateKeywordIdeas",
        })
        for v in r.get("closeVariants") or []:
            label = str(v).strip()
            if not label or label.casefold() == canonical.casefold():
                continue
            variants.append({"canonical_query":canonical,"variant_query":label,"retrieved_at":retrieved_at,
                             "source":"google_ads_close_variants"})
            observations.append({
                "query": label,
                "source": "google_ads_close_variant",
                "retrieved_at": retrieved_at,
                "search_volume_estimate": None, "monthly_searches": [],
                "unit": "canonical_membership_no_independent_volume",
                "provider_method": "GenerateKeywordIdeas",
            })
        for item in m.get("monthlySearchVolumes") or []:
            month = item.get("month")
            month_num = MONTHS.get(str(month).upper()) if not isinstance(month,int) else month
            year = safe_number(item.get("year"))
            if not year or not month_num or not 1 <= month_num <= 12:
                continue
            monthly.append({"canonical_query":canonical,"year":year,"month":month_num,
                            "month_label":f"{year}-{month_num:02d}",
                            "estimated_searches":safe_number(item.get("monthlySearches")),
                            "retrieved_at":retrieved_at,"source":"google_ads_keyword_ideas"})
    return observations, variants, monthly


class GoogleAdsKeywordAdapter:
    """Bounded and cached first-party REST adapter. Optional fakes for offline tests."""
    def __init__(self, root: Path, *, session=None, token_supplier: Callable[[], str] | None=None,
                 customer_id: str|None=None, login_customer_id: str|None=None, api_version: str|None=None):
        self.root = Path(root)
        try:
            from dotenv import load_dotenv
            load_dotenv(self.root / ".env", override=False)
        except ImportError:
            pass
        customer_id = customer_id or os.getenv("GOOGLE_ADS_CUSTOMER_ID", "")
        self.customer_id = re.sub(r"\D", "", customer_id)
        if len(self.customer_id) != 10:
            raise GoogleAdsConfigError("Set a valid 10-digit GOOGLE_ADS_CUSTOMER_ID in local .env")
        login_customer_id = login_customer_id or os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
        self.login_customer_id = re.sub(r"\D", "", login_customer_id)
        if self.login_customer_id and len(self.login_customer_id) != 10:
            raise GoogleAdsConfigError("GOOGLE_ADS_LOGIN_CUSTOMER_ID must be a 10-digit manager ID")
        self.api_version = api_version or os.getenv("GOOGLE_ADS_API_VERSION", DEFAULT_API_VERSION)
        if not re.fullmatch(r"v\d+", self.api_version):
            raise GoogleAdsConfigError("API version must be v26 or another supported vNN")
        self.session = session or requests.Session()
        self.token_supplier = token_supplier or (lambda: default_access_token(self.root))

    @staticmethod
    def build_seeds(focus: str, topic: str) -> list[str]:
        """Generate from category and subject; NEVER names of prespecified rivals."""
        seeds = [topic.strip(), "cgm", focus.strip(), f"{topic.strip()} comparison", f"{focus.strip()} vs"]
        unique = list(dict.fromkeys(s for s in seeds if s))
        return unique[:20]

    def _post_page(self, request_body:dict) -> dict:
        headers = {"Authorization": "Bearer " + self.token_supplier(), "Content-Type":"application/json"}
        if self.login_customer_id:
            headers["login-customer-id"] = self.login_customer_id
        # Developer token is optional since the September 2026 sunset.
        legacy = os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", "")
        if legacy:
            headers["developer-token"] = legacy
        url = (f"https://googleads.googleapis.com/{self.api_version}/customers/"
               f"{self.customer_id}:generateKeywordIdeas")
        try:
            response = self.session.post(url, headers=headers, json=request_body, timeout=55)
        except requests.RequestException as exc:
            raise GoogleAdsAPIError("Google Ads network failure; inspect connectivity locally") from exc
        if response.status_code >= 400:
            # Controlled error: never log headers, bearer token, client JSON, or OAuth body.
            code = "UNKNOWN"
            try:
                err = response.json().get("error", {})
                code = str(err.get("status") or err.get("code") or "UNKNOWN")[:80]
            except (ValueError, AttributeError):
                pass
            raise GoogleAdsAPIError(
                f"Google Ads API HTTP {response.status_code} ({code}). "
                "Check Basic/Standard Keyword Planning access, Ads account permissions, OAuth, and quota."
            )
        try:
            payload = response.json()
        except ValueError as exc:
            raise GoogleAdsAPIError("Google Ads returned non-JSON response") from exc
        if not isinstance(payload,dict):
            raise GoogleAdsAPIError("Google Ads returned unexpected response type")
        return payload

    def fetch(self, *, focus:str, topic:str, geo:int=2840, language_id:int=1000,
              max_rows:int=300, page_size:int=100, max_pages:int=3,
              cache_hours:int=168) -> dict[str,Any]:
        """One bounded seed search, paginated. Caches response *with original timestamp*.

        Cache keeps quota use and repeated sampling under control. Historical volume
        metrics may be retrospectively revised, so a cache is not a PIT history.
        """
        seeds = self.build_seeds(focus, topic)
        if not seeds: raise GoogleAdsConfigError("Keyword seed list cannot be empty")
        max_pages=max(1,min(10,int(max_pages)))
        page_size=max(1,min(10000,int(page_size)))
        max_rows=max(1,int(max_rows))
        body={
            "language":f"languageConstants/{int(language_id)}",
            "geoTargetConstants":[f"geoTargetConstants/{int(geo)}"],
            "keywordPlanNetwork":"GOOGLE_SEARCH",
            "includeAdultKeywords":False,
            "keywordSeed":{"keywords":seeds},
            "pageSize":min(page_size,max_rows),
        }
        key=hashlib.sha256(json.dumps({"v":self.api_version,"customer":self.customer_id,"body":body,
             "max_rows":max_rows,"max_pages":max_pages}, sort_keys=True).encode()).hexdigest()
        cache_file=self.root/"data"/"raw"/"market_intel"/"_google_ads_cache"/f"{key}.json"
        if cache_file.is_file():
            try:
                cache=json.loads(cache_file.read_text(encoding="utf-8"))
                stamp=datetime.fromisoformat(cache["fetched_at"].replace("Z","+00:00"))
                if datetime.now(timezone.utc)-stamp <= timedelta(hours=max(0,cache_hours)):
                    return {"payloads":cache["payloads"],"retrieved_at":cache["fetched_at"],
                            "cache_hit":True,"seed_terms":seeds,"pages":len(cache["payloads"])}
            except (ValueError,KeyError,TypeError):
                pass
        payloads=[]; seen_tokens=set(); seen_keywords=set(); page_token=""
        for _ in range(max_pages):
            req=dict(body)
            if page_token:
                req["pageToken"]=page_token
            p=self._post_page(req)
            payloads.append(p)
            for row in p.get("results",[]):
                term=str(row.get("text") or "").casefold()
                if term: seen_keywords.add(term)
            if len(seen_keywords)>=max_rows:
                break
            next_token=p.get("nextPageToken") or ""
            if not next_token or next_token in seen_tokens:
                break
            seen_tokens.add(next_token)
            page_token=next_token
        stamp=datetime.now(timezone.utc).isoformat(timespec="seconds")
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps({"fetched_at":stamp,"payloads":payloads},ensure_ascii=False),encoding="utf-8")
        return {"payloads":payloads,"retrieved_at":stamp,"cache_hit":False,"seed_terms":seeds,"pages":len(payloads)}
