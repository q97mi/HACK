# JACK

مساعد عربي محلي بواجهة ويب وخادم FastAPI.

## المزايا
- واجهة عربية RTL متجاوبة مع الجوال.
- محادثة أولية تعمل محلياً دون مفتاح API.
- حفظ المحادثات في SQLite.
- نقاط API للصحة والمحادثة والسجل وإعادة الضبط.
- قابل للتوسعة لاحقاً لربط نموذج لغوي حقيقي.

## المتطلبات
- Python 3.10 أو أحدث
- pip

## التشغيل على Termux أو Linux
```bash
pkg update -y
pkg install python -y
git clone https://github.com/q97mi/HACK.git
cd HACK
python -m pip install -r requirements.txt
python run.py
```
افتح في المتصفح: http://127.0.0.1:8000

للوصول من جهاز آخر على نفس الشبكة شغّل:
```bash
python run.py --host 0.0.0.0
```
ثم افتح http://IP-OF-DEVICE:8000

## API
- `GET /api/health`
- `POST /api/chat` مع JSON مثل `{"message":"مرحبا"}`
- `GET /api/history`
- `POST /api/reset`

## ملاحظات
هذه نسخة أولية محلية؛ الردود الحالية قواعد بسيطة وليست نموذج ذكاء اصطناعي متصلاً بالإنترنت. لا تضع كلمات مرور أو مفاتيح API في المستودع.
