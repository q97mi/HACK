from datetime import datetime

APP_NAME = "JACK"

def make_reply(message: str) -> str:
    """Small offline starter brain; replace with an LLM provider when configured."""
    text = message.strip()
    lowered = text.lower()

    if not text:
        return "اكتب رسالتك حتى أقدر أساعدك."
    if any(word in lowered for word in ("مرحبا", "هلا", "السلام عليكم", "اهلا", "أهلا")):
        return "أهلاً! أنا JACK. شلون أقدر أساعدك اليوم؟"
    if any(word in lowered for word in ("من أنت", "من انت", "اسمك", "who are you")):
        return "أنا JACK، مساعد عربي قيد التطوير. أعمل حالياً بوضع محلي تجريبي."
    if any(word in lowered for word in ("الوقت", "التاريخ", "today", "time")):
        return f"تاريخ الخادم الحالي: {datetime.now().astimezone().strftime('%Y-%m-%d %H:%M')}."
    if any(word in lowered for word in ("شكرا", "شكراً", "مشكور")):
        return "العفو! إذا عندك سؤال ثاني أنا جاهز."
    return (
        "وصلتني رسالتك. أنا حالياً في النسخة الأولية، وردودي محدودة "
        "لأن نموذج الذكاء الاصطناعي الحقيقي لم يتم ربطه بعد. "
        "تقدر تتابع تطوير JACK من هذه الواجهة."
    )
