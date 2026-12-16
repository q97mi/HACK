"""A narrowly scoped GitHub mailbox for Robin.

Configure ROBIN_GITHUB_TOKEN as an environment secret. The token should be a
fine-grained token restricted to q97mi/HACK with Contents: read and write.
This module only accesses robin/bridge/messages.json; it never accepts a
repository name or file path from chat input.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone

API_URL = "https://api.github.com/repos/q97mi/HACK/contents/robin/bridge/messages.json"
MAX_MESSAGES = 100
MAX_MESSAGE_CHARS = 2000


class GitHubBridgeError(RuntimeError):
    pass


def _request(method: str, payload: dict | None = None) -> dict:
    token = os.environ.get("ROBIN_GITHUB_TOKEN", "").strip()
    if not token:
        raise GitHubBridgeError(
            "لم يُضبط ROBIN_GITHUB_TOKEN. أضِفه كسرّ في بيئة التشغيل، ولا ترسله في المحادثة."
        )
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=data,
        method=method,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Robin-GitHub-Mailbox/0.1",
            **({"Content-Type": "application/json"} if data is not None else {}),
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=12) as response:
            return json.loads(response.read(256 * 1024).decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            raise GitHubBridgeError(
                "ملف صندوق الرسائل غير موجود بعد. أنشئ robin/bridge/messages.json في المستودع."
            ) from exc
        if exc.code in (401, 403):
            raise GitHubBridgeError(
                "رفض GitHub الطلب. تحقق من صلاحية Contents read/write للمستودع المحدد."
            ) from exc
        raise GitHubBridgeError(f"أعاد GitHub خطأ HTTP {exc.code}.") from exc
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        raise GitHubBridgeError(f"تعذّر الاتصال بـ GitHub: {exc}") from exc


def read_messages() -> list[dict]:
    result = _request("GET")
    try:
        raw = base64.b64decode(result["content"], validate=False).decode("utf-8")
        messages = json.loads(raw)
        if not isinstance(messages, list):
            raise ValueError("mailbox must be a list")
        return messages[-MAX_MESSAGES:]
    except (KeyError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise GitHubBridgeError("محتوى صندوق الرسائل غير صالح.") from exc


def send_message(message: str) -> str:
    message = message.strip()
    if not message or len(message) > MAX_MESSAGE_CHARS:
        raise GitHubBridgeError(f"يجب أن تكون الرسالة بين 1 و{MAX_MESSAGE_CHARS} حرف.")
    current = _request("GET")
    try:
        messages = json.loads(base64.b64decode(current["content"]).decode("utf-8"))
        if not isinstance(messages, list):
            raise ValueError("mailbox must be a list")
    except (KeyError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise GitHubBridgeError("محتوى صندوق الرسائل غير صالح.") from exc

    messages.append({
        "from": "robin",
        "message": message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    })
    messages = messages[-MAX_MESSAGES:]
    content = json.dumps(messages, ensure_ascii=False, indent=2)
    payload = {
        "message": "Robin: add message to shared mailbox",
        "content": base64.b64encode(content.encode("utf-8")).decode("ascii"),
        "sha": current["sha"],
        "branch": "main",
    }
    saved = _request("PUT", payload)
    return saved.get("commit", {}).get("html_url", "تم إرسال الرسالة إلى صندوق GitHub.")
