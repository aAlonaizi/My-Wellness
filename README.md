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

## الجزء الثاني | JSON and Gemini

انتقل إلى `ch9_p2` وأعد تشغيل الخادم. سجّل الدخول ثم افتح **View JSON Summary** في لوحة التحكم. يقرأ المسار `/api/summary/` بيانات الحساب الحالي ويعيدها عبر `JsonResponse`. جرّب فتح الرابط في نافذة خاصة لملاحظة استجابة JSON بحالة `401`.

اضغط **Try Offline Demo** لعرض رد تعليمي جاهز. يعمل هذا الزر محليًا دون مفتاح أو اتصال خارجي. لعرض الاتصال الحقيقي من جهاز المدرّس، اضبط `GEMINI_API_KEY` في طرفية الخادم ثم شغّل Django منها. عند وجود المفتاح يظهر زر **Ask Gemini**. يمكن ضبط `GEMINI_MODEL` إذا احتجت نموذجًا مختلفًا.

```bash
# Bash or zsh. Enter the key when prompted.
printf 'Gemini API key: '
read -rs GEMINI_API_KEY
printf '\n'
export GEMINI_API_KEY
python manage.py runserver
```

```powershell
# Windows PowerShell. Enter the key when prompted.
$geminiKey = Read-Host 'Gemini API key' -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $geminiKey).Password
py manage.py runserver
```

تتبّع الطلب من نموذج POST في `dashboard.html` إلى `dashboard` في `views.py` ثم `get_gemini_advice` في `pages/advisor.py`. يستخدم المثال مفتاحًا من بيئة الخادم، ويرسل إلى Gemini عدد الوجبات ومجموع السعرات والهدف التعليمي فقط. يقرأ النص من `candidates[0].content.parts` ثم يعرضه القالب عبر `{{ ai_advice }}`. عند تعذّر الاتصال يظهر تنبيه ويبقى العرض المحلي متاحًا.

[مرجع Gemini API](https://ai.google.dev/api/generate-content) · [نماذج Gemini المتاحة](https://ai.google.dev/gemini-api/docs/models)

لتشغيل اختبارات الفصل استخدم `python manage.py test`.
