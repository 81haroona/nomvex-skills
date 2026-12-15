# مهارات NOMVEX

[English](../README.md) · [Français](fr.md) · [اقرأ الأمثلة الـ٤٣ ونتائجها المتوقعة بالعربية](https://81haroona.github.io/nomvex-skills/examples-ar.html)

تساعدك المهارات العشر على التحقق من ادعاء قبل اتخاذ قرار. كل مهارة ملف نصي واحد. استخدم أمثلة خالية من الأسماء وبيانات الدخول ومعلومات العملاء.

**[جرّب فحص الإصدار](https://81haroona.github.io/nomvex-skills/#ar/release)** · [اختر المهام المناسبة لوقتك](https://81haroona.github.io/nomvex-skills/#ar/plan) · [تصفّح ١٠ مهارات و٤٣ مثالًا](https://81haroona.github.io/nomvex-skills/#ar/skills)

جرّب الأداتين من المتصفح بدون حساب أو تثبيت. غيّر نتيجة الهاتف من فتح القائمة إلى تنزيل الملف الصحيح وشاهد الفرق. [ماذا لو نجحت المحاولة الثانية بعد فشل الأولى؟](https://81haroona.github.io/nomvex-skills/#ar/release/live,pass,retry)

إذا ساعدتك مهارة في اكتشاف خطأ، أعطِ المشروع نجمة على GitHub للعودة إليه أو [شارك بمثال](../CONTRIBUTING.md) يفيد غيرك.

## جرّب فحص الإصدار

اختر [مهارة فحص الإصدار](../skills/nomvex-release-verdict/SKILL.md) وأعطِ المساعد هذا المثال.

> نجح بناء الإصدار r42 ونُشر في بيئة الإنتاج. نُزّل الإيصال الصحيح على الكمبيوتر. على الهاتف فتحت القائمة فقط. هل أقدر أقول للمستخدمين إن تنزيل الإيصال يعمل على الجهازين؟

الإجابة المتوقعة هي **غير متحقق على الهاتف**. فتح القائمة لا يثبت تنزيل الملف. المطلوب تجربة التنزيل والتأكد من سلامة الإيصال على هاتف يشغّل الإصدار نفسه. إذا تلف الملف في محاولة ونجحت التالية، يبقى التعارض قائمًا.

## اختر المهارة حسب سؤالك

- **البرمجة** — [فحص الإصدار](../skills/nomvex-release-verdict/SKILL.md)، [عزل سبب العطل](../skills/nomvex-repro-matrix/SKILL.md)، [مراجعة التسليم](../skills/nomvex-review-handoff/SKILL.md)، [توزيع وقت الفريق](../skills/nomvex-sprint-budget/SKILL.md).
- **القرار واللغة** — [المفاضلة بين خيارات محدودة](../skills/nomvex-constraint-pick/SKILL.md)، [تدقيق المصادر](../skills/nomvex-source-check/SKILL.md)، [الترجمة وحفظ المعنى](../skills/nomvex-meaning-check/SKILL.md)، [موجز المشروع](../skills/nomvex-project-brief/SKILL.md).
- **التطبيق الميداني** — [اختبار المحتوى](../skills/nomvex-content-test/SKILL.md)، [تحليل تبادلات الكرة الطائرة](../skills/nomvex-volley-review/SKILL.md).

## التثبيت داخل مشروع واحد

راجع محتوى المجلد الذي اخترته من [المهارات](../skills) ثم انسخه كاملًا إلى مجلد المشروع. استخدم `.claude/skills/` مع Claude Code و`.agents/skills/` مع Codex أو Antigravity. تجنّب استبدال نسخة موجودة قبل مراجعة الاختلافات. تقدر تجرّب التعليمات بالنص من دون تثبيت.

المهارات لا تحتاج مفاتيح أو صلاحيات تنفيذ. إعدادات المساعد هي التي تتحكم في الوصول للبيانات وتكلفة الاستخدام. راجع [حدود الأمان](../SECURITY.md) و[الأمثلة](../examples/cases.json) قبل مشاركة أي ملاحظات.
