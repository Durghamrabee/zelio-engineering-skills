# مهارات هندسة Zelio

أدوات هندسية دون اتصال ومهارات لوكيل Codex لوحدات Schneider Zelio Logic SR2 وSR3. يتحقق المشروع من اختيار العتاد ومتطلبات التصميم، ويحاكي السلوك، وينتج تقارير قابلة للمراجعة على Windows 10 وWindows 11. [English](README.md)

**النسخة المرشحة v1.0.0-rc.2** مخصصة للهندسة دون اتصال والنماذج المثبتة شكلياً. الإصدار المستقر **v0.4.1**، والتكامل التجريبي مع المحاكي في **v0.5.0-rc.1**.

## الإمكانات الهندسية

| المجال | النطاق المثبت |
|---|---|
| العتاد | 36 مرجعاً موثقاً، و34 ملفاً للتحقق دون اتصال، و22 سجل توسعة واتصال وذاكرة |
| Ladder | فحص البنية والتشابكات، وتعيين نقاط الإدخال والإخراج، ومحاكاة السلوك بالحالات |
| FBD | 60 مدخلاً في الكتالوج، و15 كتلة ممثلة، وخمسة أنواع من نقاط الربط، وتوصيلات ذات أنواع محددة ورسوم |
| التهيئة الصناعية | توافق التوسعات، وتخصيص العناوين، وتحويل القيم التناظرية والعتبات والأعطال |
| الاتصال | محاكاة سجلات Modbus وحداثة القراءات والمهلات داخل الذاكرة |
| التحقق الشكلي | 40 مبرهنة في Lean 4 ومطابقة 60 مشاهدة مختارة مع Python |
| ZelioSoft2 | تكامل تجريبي لحالات LD محددة |
| الأمثلة | 32 تصميماً تشمل المرور والمحركات والمضخات والتسلسل والإشارات التناظرية والاتصالات |

[كتالوج العتاد](docs/hardware-catalog.md) · [كتالوج FBD](docs/fbd-catalog.md) · [مصفوفة التوافق](docs/native-compatibility.md)

## البنية

```mermaid
flowchart LR
  P[Project JSON] --> V[Validation and hardware]
  V --> S[LD and FBD simulation]
  V --> I[Expansion, analog and communications mocks]
  V --> F[Lean 4 verifier]
  S --> R[Engineering report]
  I --> R
  F --> R
  N[Experimental ZelioSoft2 evidence] -.-> R
```

## التثبيت على Windows

استخدم Python 3.11 أو 3.12 بمعمارية 64 بت. ضع حزمة النسخة المرشحة في مجلد الحزم المحلي.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse zelio-engineering-skills==1.0.0rc2
```

تستخدم الحزمة الأساسية مكتبة Python القياسية. تتوفر الأمثلة في مستودع المصدر أو أرشيفه. يتطلب التحقق الشكلي أداة Lean 4.19.0 المنفصلة. [دليل التثبيت](docs/installation.md)

## البدء السريع

شغّل الأوامر من مجلد المصدر أو استخدم المسارات الكاملة للمشاريع.

```powershell
python -m zelio release doctor
python -m zelio release workflow examples/traffic-light/engineering.json
python -m zelio hardware recommend --digital-inputs 1 --digital-outputs 6
python -m zelio release workflow fbd-examples/boolean/project.json
python -m zelio formal verify examples/traffic-light/engineering.json
```

[دليل البدء](docs/quick-start.md) · [مرجع الأوامر](docs/cli.md) · [الأمثلة الهندسية](examples/README.md) · [أمثلة FBD](fbd-examples/README.md) · [الأمثلة الصناعية](industrial-examples/README.md)

## مهارات Codex

افتح المستودع في Codex أو فك أرشيف المهارات في مساحة العمل. اطلب المهارة باسمها.

`$zelio-analog`, `$zelio-communications`, `$zelio-core`, `$zelio-counters`, `$zelio-debug`, `$zelio-documentation`, `$zelio-fbd`, `$zelio-formal-modeling`, `$zelio-hardware`, `$zelio-invariant-proof`, `$zelio-ladder`, `$zelio-lean4-verification`, `$zelio-mcp`, `$zelio-model-correspondence`, `$zelio-native-diagnostics`, `$zelio-native-project`, `$zelio-native-simulation`, `$zelio-panel-design`, `$zelio-sequential`, `$zelio-testing`, `$zelio-timers`, `$zelio-troubleshooting`, `$zelio-validation`, `$zelio-wiring`

[فهرس المهارات](docs/skills.md)

## الأدلة والقيود

يعرض الأمر `python -m zelio release capabilities` نطاق الأدلة لكل وظيفة. يمكن تحويل التفرع المنطقي إلى أسطر متتالية ومرحلات مساعدة. ترميز التفرعات الرسومية الأصلية غير مدعوم. يقتصر توليد المؤقت الأصلي التجريبي على حالة من النوع A مع مشاهدات مأخوذة على فترات. يظل توليد FBD الأصلي ومحاكاة التوسعات الأصلية وتكافؤ التوقيت خارج النطاق.

تنطبق براهين Lean على النماذج المجردة وافتراضاتها. يستثني النطاق التحقق من دورة المسح الكاملة، وتصدير FBD ذي الحالة، والوصول العام إلى الحالات، واعتماد السلامة المادية. [التحقق الشكلي](docs/formal-verification.md) · [القيود المعروفة](docs/known-limitations.md)

## الأمان والترخيص والمساهمة

استخدم الأدوات دون اتصال أو في محاكي المحرر. أبق وحدات التحكم مفصولة واحفظ المشاريع المرجعية الأصلية في مكان خاص. الشفرة الأصلية مرخصة وفق MIT. [سياسة الأمان](SECURITY.md) · [الترخيص](LICENSE) · [شروط الأطراف الثالثة](THIRD_PARTY_NOTICES.md) · [المساهمة](CONTRIBUTING.md)

يستمر التطوير في فرع منفصل مع تأجيل الإصدار المستقر. [خارطة الطريق](docs/roadmap.md) · [مصفوفة اكتمال Ladder](docs/phase13-ladder.md)
