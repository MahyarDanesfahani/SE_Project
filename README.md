# ZU Assistant

سامانه یکپارچه دستیار هوشمند دانشجویان دانشگاه زنجان.

## اسناد

- [SRS پروژه](SRS_README.md)
- [وضعیت پیاده‌سازی](docs/IMPLEMENTATION_STATUS.md)

## ساختار

- `backend/` — FastAPI، SQLAlchemy و Alembic
- `frontend/` — Next.js و TypeScript
- `infra/` — سرویس‌های زیرساختی توسعه
- `docs/` — وضعیت و تصمیم‌های فنی

API چارت درسی:

- `POST /api/v1/curricula`
- `GET /api/v1/curricula/{curriculum_id}`
- `POST /api/v1/curricula/{curriculum_id}/courses`
- `POST /api/v1/curricula/{curriculum_id}/import/preview` — فایل CSV/XLSX، بدون ثبت نهایی
- `POST /api/v1/curricula/{curriculum_id}/import/confirm` — تأیید ردیف‌های اصلاح‌شده و ثبت تراکنشی
- `POST /api/v1/curricula/{curriculum_id}/courses/{course_id}/prerequisites` — ثبت پیش‌نیاز/هم‌نیاز
- `GET /api/v1/curricula/{curriculum_id}/courses/{course_id}/prerequisites` — مشاهده روابط
- `POST /api/v1/offerings/terms` — ایجاد نیمسال
- `POST /api/v1/offerings` — ایجاد گروه درسی
- `POST /api/v1/offerings/{offering_id}/sessions` — افزودن جلسه زمانی
- `POST /api/v1/offerings/schedule/generate` — تولید سناریوهای بدون تداخل زمانی
- `POST /api/v1/academic-records` — ثبت سابقه درس
- `GET /api/v1/academic-records` — مشاهده سوابق خود دانشجو
- `POST /api/v1/grades` — ثبت نمره
- `GET /api/v1/grades` — مشاهده نمره‌ها
- `GET /api/v1/grades/gpa` — محاسبه معدل وزنی تأییدشده
- `POST /api/v1/exams` و `GET /api/v1/exams` — مدیریت امتحانات
- `POST/GET/PUT/DELETE /api/v1/exams` — مدیریت کامل امتحانات
- `POST/GET/PUT/DELETE /api/v1/tasks` — مدیریت کامل وظایف
- `GET /api/v1/calendar` — تقویم یکپارچه امتحانات و وظایف
- `POST /api/v1/announcements` — ثبت اطلاعیه با منبع
- `GET /api/v1/announcements?search=...&category=...` — جست‌وجو و فیلتر اطلاعیه‌ها
- `GET /api/v1/dashboard` — داشبورد تجمیعی دانشجو
- `POST /api/v1/surveys` — ایجاد نظرسنجی
- `POST /api/v1/surveys/{survey_id}/responses` — ثبت پاسخ یک‌باره
- `GET /api/v1/surveys/{survey_id}/results` — نتیجه پس از حداقل پاسخ
- `GET /api/v1/meal/connection` — وضعیت اتصال پورتال تغذیه
- `GET /api/v1/meal/menu` — منوی ثبت‌شده/آزمایشی
- `POST /api/v1/meal/reservations/{menu_item_id}` — درخواست رزرو داخلی آزمایشی
- `POST /api/v1/ai/chat` — گفت‌وگوی کنترل‌شده با وضعیت Provider
- `GET /api/v1/notifications?unread_only=true` — اعلان‌های کاربر
- `POST /api/v1/notifications/{notification_id}/read` — علامت‌گذاری به‌عنوان خوانده‌شده
- `GET /api/v1/audit/me` — مشاهده رویدادهای امنیتی حساب خود
- ثبت اطلاعیه، ساخت نظرسنجی و ورود منوی غذا فقط برای نقش `admin` یا `university_admin` مجاز است.
- `POST /api/v1/auth/refresh` و `POST /api/v1/auth/logout` — تمدید و لغو نشست

فهرست کامل موارد ناقص و وابسته به دسترسی بیرونی در [BACKLOG.md](docs/BACKLOG.md) ثبت شده است.

## اجرای اولیه

```powershell
docker compose -f infra/docker-compose.yml up -d db
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

سپس `http://localhost:8000/api/v1/health` را باز کنید.

برای اجرای migration و seed اولیه:

```powershell
cd backend
alembic upgrade head
python scripts/seed.py
```

برای اجرای سریع Local Demo، فایل `backend/.env` از SQLite استفاده می‌کند؛ این فایل محلی است و نباید commit شود. محیط تحویل همچنان PostgreSQL است.

حساب نمایشی Local Demo:

```text
email: demo@znu.local
password: Demo12345!
role: student
```

این حساب فقط برای محیط محلی ساخته شده و مدیر نیست.

## وضعیت

این پروژه در فاز صفر توسعه است. قابلیت‌ها نباید تا زمان پیاده‌سازی واقعی، تست و ثبت در [IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) تکمیل‌شده تلقی شوند.

## نقص باز: اتصال تغذیه دانشگاه

منبع رسمی تغذیه `https://student.znu.ac.ir/` است، اما API یا مجوز رسمی اتصال هنوز در اختیار پروژه نیست. تا زمان دریافت مستندات/API و مجوز دانشگاه، فقط منوی دستی و درخواست رزرو داخلی با وضعیت `pending_internal` مجاز است؛ این وضعیت به معنی رزرو رسمی غذا نیست. رمز عبور، CAPTCHA و MFA نباید دور زده یا در پروژه ذخیره شوند.
