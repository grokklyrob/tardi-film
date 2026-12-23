"""Optional BYO-account jobs. No keys, uploads or network on the default path."""

import hashlib
import json
import os
import re
from http.client import HTTPSConnection

from .project import check_keys, require

HOSTS = {"fal": "queue.fal.run", "replicate": "api.replicate.com"}
KEYS = {"fal": ("FAL_KEY", "Key"), "replicate": ("REPLICATE_API_TOKEN", "Bearer")}


def request(provider, path, key, data=None):
    # Fixed HTTPS origin, no redirects or transport retries. Never send a key to a media URL.
    conn = HTTPSConnection(HOSTS[provider], timeout=45)
    try:
        headers = {
            "Authorization": f"{KEYS[provider][1]} {key}",
            "Content-Type": "application/json",
        }
        conn.request(
            "POST" if data is not None else "GET",
            path,
            None if data is None else json.dumps(data).encode(),
            headers,
        )
        response = conn.getresponse()
        require(
            200 <= response.status < 300,
            f"{provider} HTTP {response.status}. Check the provider dashboard.",
        )
        result = json.loads(response.read(4_000_000))
        require(isinstance(result, dict), "Expected a job object from provider")
        return result
    finally:
        conn.close()


def token(provider):
    env = KEYS[provider][0]
    key = os.getenv(env)
    require(key, f"Set {env} locally before using this provider")
    return key


def validate_model(provider, model):
    require(provider in HOSTS, "Provider must be fal or replicate")
    require(
        isinstance(model, str)
        and re.fullmatch(
            r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*(/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*)+", model
        ),
        "Use a provider model slug, never a URL",
    )
    if provider == "replicate":
        require(model.count("/") == 1, "Replicate expects owner/name")


def submit(path, receipt=None):
    raw = path.read_bytes()
    spec = json.loads(raw)
    check_keys(spec, "provider model input")
    provider, model, inputs = spec.get("provider"), spec.get("model"), spec.get("input")
    validate_model(provider, model)
    require(
        isinstance(inputs, dict) and inputs,
        "Supply model input as a nonempty JSON object",
    )
    route = "/" + model if provider == "fal" else f"/v1/models/{model}/predictions"
    payload = inputs if provider == "fal" else {"input": inputs}
    record = dict(
        provider=provider, model=model, sha256=hashlib.sha256(raw).hexdigest()
    )
    if receipt is None:
        return dict(
            **record,
            dry_run=True,
            endpoint="https://" + HOSTS[provider] + route,
            fields=sorted(inputs),
        )
    require(receipt.name.endswith(".receipt.json"), "Use a new .receipt.json path")
    key = token(provider)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    # Reserve this take before sending. If the response is lost, preserve the marker.
    with receipt.open("x") as f:
        json.dump(dict(**record, state="uncertain"), f)
        f.flush()
        os.fsync(f.fileno())
    try:
        result = request(provider, route, key, payload)
        if provider == "fal":
            job = result["request_id"]
            base = result["response_url"].removeprefix("https://queue.fal.run/")
            suffix = "/requests/" + job
            require(base.endswith(suffix), "Unexpected result URL")
            record["queue"] = base[: -len(suffix)]
            validate_model("fal", record["queue"])
        else:
            job = result["id"]
        require(re.fullmatch("[a-zA-Z0-9_-]+", job), "Unexpected job ID")
        record.update(id=job, state="submitted")
        receipt.write_text(json.dumps(record, indent=2) + "\n")
    except Exception as exc:
        raise ValueError(
            f"Check {provider} history before any retry. Receipt {receipt} may be uncertain. {exc}"
        ) from exc
    return record


def status(receipt):
    rec = json.loads(receipt.read_bytes())
    require(
        rec.get("state") == "submitted",
        "Uncertain submission. Reconcile against provider history before retrying.",
    )
    provider, job = rec["provider"], rec["id"]
    validate_model(provider, rec["model"])
    require(re.fullmatch("[a-zA-Z0-9_-]+", job), "Invalid request ID")
    key = token(provider)
    if provider == "fal":
        validate_model(provider, rec["queue"])
        base = "/" + rec["queue"] + "/requests/" + job
        state = request(provider, base + "/status", key)["status"]
        output = (
            request(provider, base, key).get("video") if state == "COMPLETED" else None
        )
        if isinstance(output, dict):
            output = output.get("url")
    else:
        result = request(provider, "/v1/predictions/" + job, key)
        state, output = result["status"], result.get("output")
    return dict(provider=provider, id=job, status=state, output=output)
