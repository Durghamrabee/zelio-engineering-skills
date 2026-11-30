# مهارات هندسة Zelio

عشر مهارات لوكيل Codex مخصصة لوحدات Schneider Zelio Logic SR2/SR3 وبرنامج Zelio Soft 2. يتضمن الإصدار 0.2.0 محرك تحقق محلياً ومكتبة من أربعة مشاريع تعليمية. [English](README.md)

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
python -m unittest discover -s tests -v
```

يتضمن المثال مدخلاً واحداً للتمكين وستة مخرجات. عند تعطيل التمكين مع توفر الطاقة تظهر الإشارتان الحمراوان في المحاكاة. عند فقدان الطاقة تنطفئ جميع المخرجات. يبدأ التسلسل بعد عودة الطاقة بفترة إضاءة حمراء للاتجاهين. راجع [جدول المدخلات والمخرجات ومخطط LD وحالات الاختبار](examples/traffic-light/README.md) و[تقرير التنفيذ](docs/implementation-report.md).

تشمل [مكتبة الأمثلة](examples/README.md) إشارات المرور، وعكس اتجاه المحرك، وبدء التشغيل نجمة–مثلث، والتحكم في مستوى الخزان. يميّز الإصدار الجديد بين الأخطاء والتحذيرات وفحوص ZelioSoft2 المطلوبة. راجع [دليل الأوامر](docs/cli.md) و[مخطط المشروع](docs/project-schema.md). محاكاة بايثون مخصصة لأوامر التحكم وتبقى مطابقة تنفيذ LD في ZelioSoft2 بحاجة إلى تحقق مستقل. تخضع المساهمات الأصلية لترخيص [MIT](LICENSE).
