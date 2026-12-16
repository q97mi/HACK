"""Interactive Arabic CLI for the Robin prototype."""
from __future__ import annotations

from robin import __version__
from robin.tools import fetch_public_page, linux_readonly
from robin.github_bridge import GitHubBridgeError, read_messages, send_message


HELP = """أنا روبن، مساعد Linux وبحث عام تجريبي.

الأوامر:
  /help                 عرض هذه المساعدة
  /linux status         معلومات النظام
  /linux disk           مساحة الأقراص
  /linux memory         الذاكرة
  /linux identity       هوية العملية الحالية
  /web https://...      قراءة صفحة HTTPS عامة
  /quit                 خروج

ملاحظة: أوامر Linux للقراءة فقط، ولا أنفذ أوامر shell حرة.
"""


def main() -> None:
    print(f"ROBIN v{__version__} — مساعد Linux العربي")
    print("اكتب /help للمساعدة. لا تضع كلمات مرور أو مفاتيح في المحادثة.")
    while True:
        try:
            line = input("\nأنت > ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nروبن > إلى اللقاء.")
            return

        if not line:
            continue
        if line == "/quit":
            print("روبن > إلى اللقاء.")
            return
        if line == "/help":
            print(HELP)
            continue
        if line.startswith("/linux "):
            action = line.split(maxsplit=1)[1].strip()
            print("روبن >")
            print(linux_readonly(action))
            continue
        if line.startswith("/web "):
            url = line.split(maxsplit=1)[1].strip()
            print("روبن >")
            print(fetch_public_page(url))
            continue

        print(
            "روبن > وصلتني رسالتك. هذه نسخة أولية؛ لا تحتوي بعد على نموذج لغوي "
            "متصل. استخدم /help لمعرفة أدوات Linux والويب المتاحة."
        )


if __name__ == "__main__":
    main()
