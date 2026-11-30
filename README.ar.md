# مهارات هندسة Zelio

أربع وعشرون مهارة لوكيل Codex مخصصة لوحدات Schneider Zelio Logic SR2/SR3 وبرنامج Zelio Soft 2. تتضمن المكتبة ستة عشر مشروعاً تعليمياً وتدعم تقارير بصيغ JSON وMarkdown وCSV. [English](README.md)

**الإصدار المستقر هو v0.4.1.** تحفظ النسخة التجريبية v0.5.0-rc.1 اختبارات المحاكي للطرازين SR2A101FU وSR3B261BD. تشمل أدلة إشارات المرور دورتين مرصودتين وإعادة التشغيل من المراحل الست. ما زال التحقق من التوقيت الدقيق والتشابك المستمر معلقاً. [مصفوفة التوافق](docs/native-compatibility.md)

تضيف المرحلة السادسة 34 ملفاً تعريفياً اختُبرت للتحقق دون اتصال، مع مقارنة الطرازات وفحص التوسعات واقتراح الأجهزة وتحليل الترحيل دون تعديل ملفات المشروع. استخدم `python -m zelio hardware list` لعرض الكتالوج. [كتالوج الأجهزة](docs/hardware-catalog.md) · [مرجع الأوامر](docs/cli.md)

تضيف المرحلة السابعة تمثيلاً مستقلاً لمخططات FBD مع التحقق من أنواع المنافذ، والمحاكاة دون اتصال، وإنشاء رسومات SVG. تتضمن الأمثلة الثمانية سيناريوهات اختبار وقوائم تحقق للمحاكي. لم يُتحقق من تنفيذ مخططات FBD في ZelioSoft2. [كتالوج FBD](docs/fbd-catalog.md) · [الأمثلة](fbd-examples/README.md)

تضيف المرحلة الثامنة التحقق من تهيئة وحدات التوسعة، وتحويل الإشارات التناظرية، ومحاكاة كلمات Modbus داخل الذاكرة. استخدم `python -m zelio expansion list` أو `python -m zelio communication list`. لا تفتح المحاكاة أي اتصال بجهاز تحكم. [دليل التوسعة والاتصال](docs/industrial-engine.md) · [الأمثلة الصناعية](industrial-examples/README.md)

تضيف المرحلة التاسعة أربعة مهارات للتحقق الشكلي باستخدام Lean 4. يشمل التحقق نموذج توقيت إشارات المرور، وتنافي أوامر المخارج، وحداثة بيانات الاتصال، وسيناريوهات مختارة من مخططات FBD. استخدم `python -m zelio formal doctor` لفحص بيئة العمل. تبقى نتائج محاكي ZelioSoft2 مستقلة عن البراهين الشكلية. [دليل التحقق الشكلي](docs/formal-verification.md)

تجمع المرحلة العاشرة متطلبات المشروع، واختيار العتاد، وتخصيص نقاط الإدخال والإخراج، والمحاكاة، والتحقق الشكلي، وإعداد التقارير في أمر واحد. ابدأ باستخدام `python -m zelio release doctor` ثم جرّب `python -m zelio release workflow examples/traffic-light/engineering.json`. تعمل الحزمة الأساسية دون تبعيات تشغيل خارجية. [دليل البدء](docs/quick-start.md) · [التثبيت](docs/installation.md) · [القيود المعروفة](docs/known-limitations.md)

| المهارة | الاستخدام |
|---|---|
| `zelio-core` | تحديد نطاق المشروع والتهيئة وتوثيق الأدلة |
| `zelio-ladder` | تصميم شبكات LD وخطوات التسلسل والتشابك |
| `zelio-timers` | اختيار المؤقتات ووحداتها وضبط إعادة التهيئة والاحتفاظ |
| `zelio-counters` | عد النبضات وضبط اتجاه العد وإعادة التهيئة |
| `zelio-hardware` | مراجعة المدخلات والمخرجات والقيود حسب الطراز |
| `zelio-debug` | المحاكاة دون اتصال وتشخيص الأخطاء |
| `zelio-validation` | التحقق الهندسي ومراجعة التعارضات |
| `zelio-wiring` | مراجعة جداول الأطراف والإشارات |
| `zelio-documentation` | توثيق المتطلبات والتصميم والأدلة |
| `zelio-testing` | إعداد حالات الاختبار ومراجعة نتائج المحاكاة |

## التثبيت في Codex CLI

افتح Codex CLI من المجلد الجذري لنسخة المستودع المحلية. يكتشف Codex المهارات في `.agents/skills/`. استخدم اسم المهارة مثل `$zelio-ladder` أو القائمة `/skills`. للاستخدام في مشروع آخر انسخ مجلدات المهارات إلى `.agents/skills/` في ذلك المشروع، أو إلى `~/.agents/skills/` لإتاحتها على مستوى المستخدم. تحتاج أوامر المثال إلى الوصول إلى نسخة المستودع.

## التشغيل والاختبار

نفّذ الأوامر من جذر المستودع باستخدام Python 3.11 أو أحدث. تعتمد الأدوات على المكتبة القياسية.

```text
python -m zelio validate examples/traffic-light/project.json
python -m zelio simulate examples/traffic-light/project.json
python -m zelio report examples/star-delta/engineering.json
python -m zelio check-interlocks examples/forward-reverse/engineering.json
python -m zelio list-hardware --extensions
python -m zelio report examples/four-direction-traffic/engineering.json --section interlocks --format csv
python -m unittest discover -s tests -v
```

يتضمن المثال مدخلاً واحداً للتمكين وستة مخرجات. عند تعطيل التمكين مع توفر الطاقة تظهر الإشارتان الحمراوان في المحاكاة. عند فقدان الطاقة تنطفئ جميع المخرجات. يبدأ التسلسل بعد عودة الطاقة بفترة إضاءة حمراء للاتجاهين. راجع [جدول المدخلات والمخرجات ومخطط LD وحالات الاختبار](examples/traffic-light/README.md) و[تقرير التنفيذ](docs/implementation-report.md).

تشمل [مكتبة الأمثلة](examples/README.md) إشارات المرور، وعكس اتجاه المحرك، وبدء التشغيل نجمة–مثلث، والتحكم في مستوى الخزان. يميّز الإصدار الجديد بين الأخطاء والتحذيرات وفحوص ZelioSoft2 المطلوبة. راجع [دليل الأوامر](docs/cli.md) و[مخطط المشروع](docs/project-schema.md). محاكاة بايثون مخصصة لأوامر التحكم وتبقى مطابقة تنفيذ LD في ZelioSoft2 بحاجة إلى تحقق مستقل. تخضع المساهمات الأصلية لترخيص [MIT](LICENSE).

راجع [كتالوج الأجهزة](docs/hardware-catalog.md) و[فهرس المهارات](docs/skills.md) و[دليل المحاكاة المتقدمة](docs/advanced-simulation.md) لنمذجة القياسات التناظرية والتخلفية والعدادات والأعطال. مشروع التحويل بين مصادر التغذية نموذج مفاهيمي فقط. تظل الحماية الكهربائية المستقلة والتشابكات المادية ضرورية في أي تصميم ميداني.
