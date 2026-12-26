<div align="center">
  <img src="https://raw.githubusercontent.com/ardavanshamroshan/forge-kit/main/.github/readme/banner.png" alt="Forge Kit" width="100%">
</div>

<p align="center"><a href="README.md">English</a> · <a href="README.md#create-a-project">راه‌اندازی کامل</a> · <a href="README.md#generated-layout">ساختار پروژه</a></p>

<h1 dir="rtl" lang="fa">ساخت پروژهٔ ماژولار با Forge Kit</h1>

<p dir="rtl" lang="fa">وقتی توسعهٔ سرویس‌های FastAPI را شروع کردم، می‌خواستم مثل لاراول بتوانم سرویس‌ها را ثبت کنم، وابستگی‌ها را از یک محل بگیرم و ماژول‌ها را از ترمینال بسازم. برای همین هسته و ابزار خط فرمان را جدا نوشتم. با Forge Kit هر دو را به پروژهٔ تازه وصل می‌کنم.</p>

<p dir="rtl" lang="fa">قالب پروژه از SQLAlchemy برای کار ناهمگام با پایگاه داده، از Alembic برای تغییر ساختار جداول و از Redis استفاده می‌کند. کد هر قابلیت در پوشهٔ خودش زیر <code dir="ltr">modules/</code> قرار می‌گیرد.</p>

<h2 dir="rtl" lang="fa">ساخت فروشگاه نمونه</h2>

<p dir="rtl" lang="fa">برای این مثال به پایتون ۳٫۱۲ یا جدیدتر، Git و uv نیاز دارید. در پوشه‌ای خالی شروع کنید. پروژهٔ فروشگاه به نسخه‌های محلی هسته و ابزار خط فرمان وابسته است، پس هر سه مخزن را کنار آن نگه دارید.</p>

```bash
git clone https://github.com/ardavanshamroshan/forge-runtime.git
git clone https://github.com/ardavanshamroshan/forge-console.git
git clone https://github.com/ardavanshamroshan/forge-kit.git
cd forge-kit
uv sync
uv run forge init shop-api --path .. --core ../forge-runtime --console ../forge-console
cd ../shop-api
uv sync
uv run python -m unittest discover -s tests -v
uv run python -m app.console module:make courses
uv run python -m app.console module:list
```

<p dir="rtl" lang="fa">آزمون اولیه مسیر سلامت برنامه را بدون اجرای سرویس‌های بیرونی بررسی می‌کند. در فهرست آخر باید ماژول <code dir="ltr">courses</code> را ببینید. برای اجرای خود برنامه، تنظیمات PostgreSQL و Redis را در <code dir="ltr">.env</code> کامل کنید و هر دو سرویس را راه بیندازید.</p>

<p dir="rtl" lang="fa">برای بررسی ثبت و راه‌اندازی سرویس‌ها، <a href="https://github.com/ardavanshamroshan/forge-runtime/blob/main/README.fa.md">راهنمای هسته</a> و برای ساخت ماژول و اجرای تغییرات پایگاه داده، <a href="https://github.com/ardavanshamroshan/forge-console/blob/main/README.fa.md">راهنمای خط فرمان</a> را بخوانید.</p>
