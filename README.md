# Shortfilm Generator

أداة CLI احترافية لتوليد مشاهد فيديو قصيرة عبر OpenRouter مع:

- إعدادات آمنة عبر متغيرات البيئة
- تحقق صارم للمدخلات
- Retry/Timeout/Backoff للاتصال
- Polling ذكي مع حد أقصى للمحاولات
- Logging احترافي (نصي أو JSON)
- حفظ منظم للمخرجات والـ metadata

## التثبيت

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install .
```

> إذا أردت التثبيت بصيغة editable عبر `pip install -e .`، تأكد أن نسخة `pip` حديثة وتدعم PEP 660.

## الإعداد

انسخ ملف البيئة:

```bash
cp .env.example .env
```

ثم ضع المفتاح داخل `.env`:

```env
OPENROUTER_API_KEY=...
```

## الاستخدام

### توليد مشهد كامل (Submit + Poll + Download)

```bash
shortfilm generate \
  --prompt "Ground-level cinematic handheld shot in New York City at night..." \
  --duration 5 \
  --resolution 720p \
  --fps 24
```

### فحص الحالة يدويًا

```bash
shortfilm status --polling-url "https://openrouter.ai/api/v1/videos/jobs/..."
```

### تنزيل رابط فيديو مباشر

```bash
shortfilm download --url "https://.../video.mp4" --output "./outputs/scene.mp4"
```

## الاختبارات

```bash
pip install .[dev]
pytest -q
```

## توافق الإصدارات

- المشروع يعمل على [`Python 3.9+`](pyproject.toml:10).
- إذا ظهر خطأ متعلق بالإصدار، تحقق من `python --version` داخل البيئة الافتراضية.
