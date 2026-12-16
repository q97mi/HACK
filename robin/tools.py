"""Small, constrained tools for Robin. No shell execution or system changes."""
from __future__ import annotations

import ipaddress
import shutil
import socket
import subprocess
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_BYTES = 1024 * 1024
TIMEOUT_SECONDS = 8

# Fixed commands only. Arguments are not accepted from user input.
LINUX_COMMANDS = {
    "status": ["uname", "-a"],
    "disk": ["df", "-h"],
    "memory": ["free", "-h"],
    "identity": ["id"],
}


def linux_readonly(action: str) -> str:
    """Run one fixed, read-only diagnostic command."""
    command = LINUX_COMMANDS.get(action)
    if command is None:
        return "هذا الفحص غير موجود في قائمة الأوامر المسموحة."
    if shutil.which(command[0]) is None:
        return f"الأداة {command[0]} غير مثبتة في النظام."
    try:
        result = subprocess.run(
            command,
            check=False,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            shell=False,
        )
    except subprocess.TimeoutExpired:
        return "انتهت مهلة فحص النظام."
    output = (result.stdout or result.stderr).strip()
    return output[:12000] or f"انتهى الأمر برمز {result.returncode} دون مخرجات."


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Redirects are not followed; the user can inspect the destination first.
        return None


def _validate_public_https_url(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme.lower() != "https":
        raise ValueError("يسمح روبن بروابط HTTPS فقط.")
    if not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("الرابط غير صالح أو يحتوي بيانات اعتماد.")
    if parsed.port not in (None, 443):
        raise ValueError("يسمح بالمنفذ HTTPS القياسي 443 فقط.")

    host = parsed.hostname.rstrip(".")
    try:
        addresses = {ipaddress.ip_address(host)}
    except ValueError:
        try:
            addresses = {
                ipaddress.ip_address(item[4][0])
                for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
            }
        except OSError as exc:
            raise ValueError(f"تعذّر حل اسم النطاق: {exc}") from exc

    if not addresses:
        raise ValueError("لم يُعثر على عنوان للشبكة.")
    if any(not address.is_global for address in addresses):
        raise ValueError("رُفض الرابط لأنه يحل إلى عنوان غير عام أو محلي.")
    return url


def fetch_public_page(url: str) -> str:
    """Fetch a public HTTPS page, without credentials, redirects, or writes."""
    try:
        safe_url = _validate_public_https_url(url)
        request = Request(
            safe_url,
            headers={"User-Agent": "Robin-Assistant/0.1 (read-only research)"},
            method="GET",
        )
        opener = build_opener(_NoRedirect)
        with opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            content_type = response.headers.get("Content-Type", "")
            if not (
                content_type.startswith("text/")
                or "json" in content_type
                or "xml" in content_type
            ):
                return f"نوع المحتوى غير نصي، لذلك لم يعرضه روبن: {content_type}"
            data = response.read(MAX_BYTES + 1)
            if len(data) > MAX_BYTES:
                data = data[:MAX_BYTES]
                note = "\n[اقتُطع المحتوى عند 1 MiB]"
            else:
                note = ""
            charset = response.headers.get_content_charset() or "utf-8"
            return data.decode(charset, errors="replace")[:12000] + note
    except HTTPError as exc:
        if 300 <= exc.code < 400:
            return f"أعاد الموقع تحويلاً HTTP {exc.code}. لم يتبعه روبن تلقائياً."
        return f"استجاب الموقع بخطأ HTTP {exc.code}."
    except (ValueError, URLError, OSError, TimeoutError) as exc:
        return f"تعذّر جلب الصفحة: {exc}"
