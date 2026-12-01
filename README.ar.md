<p align="center"><img src="docs/assets/project-banner.svg" alt="Zelio Engineering Skills — independent industrial automation toolkit" width="100%"></p>

<p align="center"><strong>Windows 10 / 11 · Python 3.11 / 3.12 · Lean 4.19.0 · MIT</strong></p>

[English](README.md) · [البدء السريع](docs/quick-start.md) · [فهرس الوثائق](docs/index.md) · [القدرات](#القدرات-الهندسية) · [خارطة الطريق](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md)

# نظرة عامة على المشروع

منظومة هندسية مستقلة تعمل دون اتصال، تضم أدوات برمجية و**24 مهارة لوكيل Codex** لأجهزة Schneider Zelio Logic SR2/SR3. تساعد على توصيف المتطلبات، والتحقق من العتاد والمنطق، ومحاكاة النماذج الموثقة، وإنتاج أدلة هندسية قابلة للمراجعة. المشروع ليس منتجاً رسمياً لشركة Schneider Electric.

> **حالة المشروع: متوقف مؤقتاً بعد Phase 13B (1 ديسمبر 2026).** المستقر: `v0.4.1` · المرشح المحمي: `v1.0.0-rc.2` · التكامل التجريبي: `v0.5.0-rc.1`. يحتوي الفرع الرئيسي على الأساس المعتمد RC.2 وتوثيق العرض، ويستمر التطوير المتقدم في فرع منفصل. [نقطة الاستئناف](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md).

| 24 | 32 | 36 | 40 |
| :--: | :--: | :--: | :--: |
| مهارة Codex | مثال هندسي | مرجع متحكم موثق | مبرهنة Lean |

## ابدأ من هنا

| الهدف | الدليل |
|---|---|
| تثبيت الأدوات أو بناؤها | [التثبيت على Windows](docs/installation.md) |
| تشغيل سير عمل هندسي | [البدء السريع](docs/quick-start.md) |
| الأوامر وصيغ المشاريع | [CLI](docs/cli.md) · [بنية LD](docs/project-schema.md) · [صيغة FBD](docs/fbd-ir.md) |
| اختيار المتحكم والتوسعات | [كتالوج العتاد](docs/hardware-catalog.md) · [التهيئة الصناعية](docs/industrial-engine.md) |
| الإثباتات والتكامل الأصلي | [التحقق الشكلي](docs/formal-verification.md) · [إعداد التكامل الأصلي](docs/native-integration.md) |
| تصفح جميع الوثائق | [مركز التوثيق](docs/index.md) |

## القدرات الهندسية

| المجال | نطاق الأدلة |
|---|---|
| العتاد | 36 مرجعاً موثقاً، 34 ملف تحقق دون اتصال، 22 سجل توسعة واتصال وذاكرة |
| Ladder (LD) | فحص البنية، محاكاة السلوك بالحالات، تعيين I/O وتحليل التشابكات |
| FBD | 60 مدخلاً في الكتالوج، 15 كتلة ممثلة دون اتصال، 5 أنواع نقاط ربط ورسوم ذات توصيلات محددة الأنواع |
| التهيئة الصناعية | توافق العتاد، تخصيص العناوين، التحويل التناظري والعتبات والأعطال |
| الاتصالات | نماذج Modbus داخل الذاكرة وحداثة البيانات والمهلات؛ دون اتصال حي |
| التحقق الشكلي | 40 مبرهنة Lean و60 مشاهدة مطابقة مع Python |
| ZelioSoft2 | توليد ومحاكاة تجريبيان لحالات LD محددة |

[القيود](docs/known-limitations.md) · [مصفوفة التوافق](docs/native-compatibility.md)

## البنية الهندسية

```mermaid
flowchart TD
  A[Engineering specification] --> B[Hardware and schema validation]
  B --> C[LD behavioral model]
  B --> D[FBD graph and simulation]
  B --> E[Analog and communication mocks]
  B --> F[Lean 4 verification]
  C --> G[Evidence and engineering report]
  D --> G
  E --> G
  F --> G
  N[Experimental ZelioSoft2 simulation] -.-> G
```

[تفاصيل البنية](docs/architecture.md)

## البدء السريع على Windows

استخدم Python 3.11 أو 3.12 بمعمارية 64 بت. ضع حزمة RC.2 المراجعة في مجلد محلي معتمد؛ الحزمة غير منشورة على PyPI.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install --no-index --find-links .\wheelhouse zelio-engineering-skills==1.0.0rc2
.venv\Scripts\python.exe -m zelio release doctor
```

من مجلد المصدر، باستخدام بيئة Python المناسبة:

```powershell
python -m zelio release workflow examples/traffic-light/engineering.json
python -m zelio hardware recommend --digital-inputs 1 --digital-outputs 6
python -m zelio release workflow fbd-examples/boolean/project.json
python -m zelio release capabilities
python -m zelio formal verify examples/traffic-light/engineering.json
```

تستخدم الحزمة الأساسية مكتبة Python القياسية. الأمثلة والمهارات متاحة في المصدر؛ يتطلب Lean أداة منفصلة، ويتطلب التكامل الأصلي موافقة تنفيذ صريحة. [دليل التثبيت](docs/installation.md).

## مهارات Codex

افتح المستودع في Codex أو فك أرشيف المهارات في مساحة العمل، ثم اطلب المهارة باسمها مثل `$zelio-ladder`.

| التخصص | المهارات |
|---|---|
| التصميم والتحكم | `$zelio-core` · `$zelio-ladder` · `$zelio-timers` · `$zelio-counters` · `$zelio-sequential` · `$zelio-fbd` |
| العتاد والهندسة الصناعية | `$zelio-hardware` · `$zelio-analog` · `$zelio-communications` · `$zelio-wiring` · `$zelio-panel-design` |
| التحقق والتوثيق | `$zelio-validation` · `$zelio-testing` · `$zelio-debug` · `$zelio-troubleshooting` · `$zelio-documentation` |
| التكامل الأصلي | `$zelio-mcp` · `$zelio-native-project` · `$zelio-native-simulation` · `$zelio-native-diagnostics` |
| الأساليب الشكلية | `$zelio-formal-modeling` · `$zelio-lean4-verification` · `$zelio-invariant-proof` · `$zelio-model-correspondence` |

[فهرس المهارات](docs/skills.md) · [التثبيت والاكتشاف](docs/installation.md#codex-skills)

## مكتبة الأمثلة

| المجموعة | الرابط |
|---|---|
| Ladder والتحكم | [الإشارات المرورية والمحركات والمضخات وغيرها](examples/README.md) |
| المخططات الوظيفية | [أمثلة FBD](fbd-examples/README.md) |
| التهيئة الصناعية | [التوسعات والتناظري والاتصالات](industrial-examples/README.md) |

## حالة التحقق والإصدارات

| الإصدار أو المرحلة | الحالة |
|---|---|
| `v0.4.1` | وسم الإصدار المستقر الحالي |
| `v1.0.0-rc.2` | مرشح محمي؛ اجتاز الاعتماد المحلي والتشغيلين المستضافين (10/10 مهام) |
| `v0.5.0-rc.1` | تكامل أصلي تجريبي |
| Phase 13B | تطوير LD جزئي؛ نجحت 5/5 مهام مستضافة |
| Phase 13C | أتمتة المحرر مخطط لها؛ المشروع متوقف مؤقتاً |
| `v1.0.0` | مؤجل، لم يعتمد مستقراً |

[تشغيل RC.2 الرئيسي](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46589713744) · [تشغيل الوسم](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46589713560) · [اختبارات Phase 13B](https://github.com/Durghamrabee/zelio-engineering-skills/actions/runs/46605645075) · [ملاحظات الإصدار](docs/release-notes-1.0.0-rc.2.md) · [سجل التغييرات](CHANGELOG.md)

## خارطة الطريق

| المرحلة | التركيز |
|---|---|
| 13C | أتمتة ZelioSoft2 واستكمال أدلة Ladder |
| 14 | الدعم الأصلي لأجهزة SR2/SR3 |
| 15 | محرك FBD ودعم المخططات الأصلية |
| 16 | التوسعات والاتصالات في المحاكاة |
| 17 | نماذج Lean المتقدمة والمطابقة |
| 18–19 | الدمج والاعتماد والنشر بعد الموافقة |

[خطة الاستكمال ونقطة الاستئناف](https://github.com/Durghamrabee/zelio-engineering-skills/blob/development/phase-13-native-ladder/docs/roadmap.md)

## الحدود الهندسية

تنطبق النماذج والبراهين ضمن افتراضاتها الموثقة. لم يثبت التوليد الرسومي الأصلي الكامل أو FBD الأصلي أو محاكاة التوسعات الأصلية أو تكافؤ دورة المسح والتوقيت أو اعتماد السلامة الفيزيائية. يعرض `python -m zelio release capabilities` حالة الأدلة لكل وظيفة. يمنع توصيل الأدوات بالمتحكمات أو المعدات أو الشبكات الصناعية الحية.

## الترخيص والمساهمة

الشفرة الأصلية مرخصة وفق MIT. تبقى الملفات الأصلية الخاصة خارج Git، ويجب مراجعة شروط الأطراف الثالثة.

[الترخيص](LICENSE) · [الأمان](SECURITY.md) · [المساهمة](CONTRIBUTING.md) · [شروط الأطراف الثالثة](THIRD_PARTY_NOTICES.md)
