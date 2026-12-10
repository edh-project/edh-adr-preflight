"""Signed R10 BYOI admission. Only for the bounded macbook-local profile."""
import hashlib
import hmac
import secrets
import time
from urllib.parse import urlsplit

PROFILE = "macbook-local"
PATH = "/v1/chat/completions"
USER_AGENT = "EDH-R10-Benchmark/1.0"

def access_headers(profile, provider, base, suite, repeats, model, env, body=None):
    if profile != PROFILE:
        return {}
    u = urlsplit(base)
    if (u.scheme != "https" or not u.hostname or u.username or u.password
            or u.query or u.fragment or u.path != "/v1" or u.port not in (None, 443)):
        raise ValueError("BYOI requires approved HTTPS /v1 endpoint")
    if provider != "openai-compatible" or model != "qwen4b":
        raise ValueError("BYOI requires Qwen 4B compatible gateway")
    if suite != "adr-only" or repeats != 1 or env.get("R10_EXTERNAL_APPROVED") != "true":
        raise ValueError("BYOI is restricted to nine approved requests")
    key = env.get("R10_HMAC_KEY", "")
    grant = env.get("R10_API_KEY", "")
    if (len(key) < 32 or not (32 <= len(grant) <= 128)
            or not all(c.isalnum() or c in "_-" for c in grant)
            or any(ord(c) > 127 for c in key)):
        raise ValueError("Missing or invalid BYOI credentials")
    if body is None:
        return {}
    if not isinstance(body, bytes) or len(body) > 16384:
        raise ValueError("Invalid signed request body")
    timestamp = str(int(time.time() * 1000))
    nonce = secrets.token_hex(16)
    digest = hashlib.sha256(body).hexdigest()
    grant_digest = hashlib.sha256(("Bearer " + grant).encode()).hexdigest()
    message = "\n".join(("R10-HMAC-v2", timestamp, nonce, "POST", PATH, digest, grant_digest))
    signature = hmac.new(key.encode(), message.encode(), hashlib.sha256).hexdigest()
    return {"X-R10-Timestamp": timestamp, "X-R10-Nonce": nonce,
            "X-R10-Signature": signature}

# Only fixed classifications may leave this process; never persist remote body,
# arbitrary headers, request headers, URLs or exception messages.
def http_failure(error):
    import json
    import re
    status = int(error.code)
    kind = "unclassified_http_error"
    try:
        raw = error.read(2049)
        if len(raw) <= 2048:
            try:
                obj = json.loads(raw)
            except (ValueError, UnicodeError):
                obj = None
            known = {
                (404, "route denied"): "route_denied",
                (405, "method denied"): "method_denied",
                (503, "admission ledger not configured"): "ledger_not_configured",
                (503, "admission closed"): "admission_closed",
                (403, "signature required"): "signature_required",
                (403, "signature expired"): "signature_expired",
                (403, "signature invalid"): "signature_invalid",
                (401, "grant required"): "grant_required",
                (415, "content type denied"): "content_type_denied",
                (413, "body limit"): "body_limit",
                (400, "request denied"): "request_denied",
                (409, "replay or quota denied"): "replay_denied",
                (429, "replay or quota denied"): "ledger_denied",
                (503, "replay protection unavailable"): "ledger_unavailable",
                (502, "private transport unavailable"): "private_transport_unavailable",
            }
            if isinstance(obj, dict) and set(obj) == {"error"} and isinstance(obj["error"], str):
                kind = known.get((status, obj["error"]), kind)
                if status in (400,401,403,404,405,413,429,502) and obj["error"] == "gateway denied or unavailable":
                    kind = "gateway_denied_or_unavailable"
            elif status == 403 and re.fullmatch(rb"\s*error code: 1010\s*", raw, re.I):
                kind = "cloudflare_1010"
    except Exception:
        pass
    finally:
        error.close()
    return {"http_status": status, "http_error_kind": kind}
