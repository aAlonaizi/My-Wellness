# My Wellness — Chapter 9

## تشغيل المختبر | Lab setup

ابدأ من فرع `ch9_p1` في VS Code. هذا المثال يستخدم Python 3.12 أو أحدث وDjango 6.0.6. نفّذ الأوامر من المجلد الذي يحتوي على `manage.py`.

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata chapter9_categories
python manage.py runserver
```

على Windows يمكنك استخدام `py`، وعلى macOS يمكنك استخدام `python3` حسب تثبيت المختبر. حمّل التصنيفات باستخدام `loaddata` عند الإعداد على قاعدة مختبر جديدة فقط، لأن الملف يحدد معرّفات التصنيفات مسبقًا. عند الانتقال بين جزأي الفصل في المجلد نفسه، ستجد بياناتك التجريبية نفسها.

## الجزء الأول | Dashboard

1. افتح [Sign Up](http://127.0.0.1:8000/signup/) وأنشئ حسابًا تجريبيًا.
2. افتح [Dashboard](http://127.0.0.1:8000/dashboard/) لعرض الأرقام قبل إدخال البيانات.
3. استخدم **Log a Meal** وأضف وجبتين بتاريخ اليوم في الكويت بصيغة `YYYY-MM-DD`، الأولى بسعرات `450` والثانية بسعرات `650`. اختر تصنيفًا لكل وجبة.
4. ارجع إلى **Dashboard**. ستظهر `1100` سعرة مُسجّلة، و`900` متبقية من الهدف التعليمي الثابت، وتقدم `55%`. أضف وجبة بتاريخ أمس ولاحظ ظهورها في السجل الأخير من دون دخولها في مجموع اليوم.

ابدأ شرح الكود من `pages/urls.py` ثم دالتي `dashboard` و`daily_summary` في `pages/views.py`. القالب `pages/templates/meals/dashboard.html` يعرض القيم بحلقة `for` وشريط `progress`، وتنسّقها قواعد CSS في `pages/static/css/dashboard.css`.
