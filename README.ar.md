[English](README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [العربية](README.ar.md) · [Kurmancî](README.ku.md) · [Español](README.es.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md)

# NextRole

[سير العمل والخوارزمية (بالإنجليزية)](docs/WORKFLOW.md)

**وحدة NextLife.**

![NextRole · وحدة NextLife](assets/module-cover.webp)

## الدور في NextLife

يحدد من يحق له تنفيذ كل إجراء، وضمن أي نطاق.

### النطاق وتدابير الحماية

يقتصر الإذن على الموارد والإجراءات المحددة، وقد تنتهي صلاحيته أو يُلغى. ويُفصل بين معدّ العمل والمراجع وصاحب الموافقة عند الحاجة.

![NextRole · مخطط علاقات الوحدة](assets/module-relationships.shared.svg)

*يعرض المخطط علاقات التصميم، ولا يثبت وجود تكامل تشغيلي.*

## الوحدات ذات الصلة

- [NextApproval](https://github.com/human-centered-computing/nextapproval/blob/main/README.ar.md) · يسجل قرار الشخص المخوّل بشأن نسخة المشروع التي خضعت للمراجعة.
- [NextAI](https://github.com/human-centered-computing/nextai/blob/main/README.ar.md) · بنية تحتية مشتركة للنماذج والأدوات تتحقق من الصلاحيات والموافقات المطلوبة قبل تنفيذ الإجراءات.
- [NextLog](https://github.com/human-centered-computing/nextlog/blob/main/README.ar.md) · يسجل الأحداث التشغيلية والأمنية المصرّح بها. والسجل ليس دليلًا على تحقق منفعة للناس.
- [NextEthics](https://github.com/human-centered-computing/nextethics/blob/main/README.ar.md) · يوثّق القواعد الأخلاقية وتدابير الحماية التي يحددها أشخاص مخوّلون.

## الوثائق الحالية

> يبقى التنفيذ ومشروع Compose المحلي حاليًا في إطار العمل؛ ويُعد نقل المصدر والتحقق منه عملاً منفصلاً. لا يدّعي هذا المستودع وجود نشر عامل.
>
> [المواصفات المصدرية](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextRole/README.ar.md) · [التخطيط والتحليل](https://github.com/human-centered-computing/nextroadmap/tree/main/NextRole)

> **معيار التوطين:** الإنجليزية هي اللغة المرجعية والافتراضية والاحتياطية؛ والألمانية والتركية والعربية ترجمات إلزامية قابلة للاختيار. يجوز الاحتفاظ باللغات الإضافية الموجودة. راجع [سياسة HCC](https://github.com/human-centered-computing/.github/blob/main/POLICIES.md#10-multilingual-and-universal-design).

## المستودع واعتماديات الوحدات

- **مستودع المنتج المستقل:** [NextRole](https://github.com/human-centered-computing/nextrole)
- [دليل مستودعات إطار العمل](https://github.com/human-centered-computing/nextlife-framework/blob/main/README.ar.md)

**الوحدات والمستودعات المرتبطة (مراجع تصميمية وليست دليلًا على تكامل عامل):**

- [NextID](https://github.com/human-centered-computing/nextid) · [مواصفات إطار العمل](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextID/README.ar.md)
- [NextApproval](https://github.com/human-centered-computing/nextapproval) · [مواصفات إطار العمل](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextApproval/README.ar.md)
- [NextAudit](https://github.com/human-centered-computing/nextaudit) · [مواصفات إطار العمل](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextAudit/README.ar.md)
- [NextPerson](https://github.com/human-centered-computing/next-person) · [مواصفات إطار العمل](https://github.com/human-centered-computing/nextlife-framework/blob/main/NextPerson/README.ar.md)

## الغرض

NextRole هو مساحة عمل تطبيق ضمن NextLife مخصصة لـتعريف الأدوار وإسنادها والتحكم في الوصول حسب الدور.

## معايير التصميم والقبول (مقترحة)

حدّد نطاق الدور والموافقة على إسناده والحد الأدنى من الصلاحيات والإلغاء وفصل الواجبات. يجب أن يكون منح الأدوار قابلًا للتدقيق.

## الهندسة المعمارية

تندرج هنا الإعدادات والواجهات والتكاملات الخاصة بالتطبيق. يجب أن تبقى مكونات Core المشتركة مفتوحة المصدر ذات إصدارات مستقلة، وأن تتم الإشارة إليها عبر [دليل Core المركزي](https://github.com/human-centered-computing/nextlife-framework/blob/main/Core/README.md) بدلًا من نسخها إلى هذه الوحدة.

## العمل الحالي والتنفيذ المحلي

تبقى [مساحة تطبيق NextLife الشخصية](https://github.com/muratdelen/NextLife/tree/main/apps/NextRole) مرجعًا تاريخيًا. يجب مراجعة التبعيات والتراخيص والخصوصية والأسرار قبل أي ترحيل إضافي.

تتضمن مساحة العمل الآن مشروع Compose مستقلًا. تُبنى الواجهة من `../NextLife/frontend` باستخدام إعدادات وقت التشغيل الخاصة بالوحدة من NextConfig الخاص. لكل نشر شبكته ودورة حياته المستقلتان. يُوصل إلى NextID عبر عنوان URL بدلًا من اعتماد Compose بين الوحدات.

رُحّل كود خدمة NextRole من نسخة عمل NextLife الخاصة بالمستخدم إلى `service/`.

تُحفظ إعدادات حران حصريًا في [NextConfig](https://github.com/human-centered-computing/nextconfig/tree/main/harran.edu.tr). استخدم المشغّل `scripts/module.sh`. راجع [مصدر الترحيل](https://github.com/human-centered-computing/nextlife-framework/blob/main/migration-provenance.json). أُبلغ عن نجاح فحوص SSO/API المحلية في 30 نوفمبر 2026؛ ولا يُدّعى تحويل نظام الإنتاج. يبقى التنفيذ ومشروع Compose المحلي حاليًا في إطار العمل؛ ويُعد نقل المصدر والتحقق منه عملاً منفصلاً. لا يدّعي هذا المستودع وجود نشر عامل.

## Institution-wide module and permission catalog

يشمل الكتالوج 45 وحدة و 229 تعريف صلاحية. يوفر NextConfig البيانات عبر `NEXTROLE_AUTHORIZATION_CATALOG`. تبقى أدوار NextID الحالية محفوظة. لا يعني تعريف صلاحية مخططة أن العملية منفذة أو الخدمة نشطة. لا تُمنح الأدوار تلقائياً.

تبقى هوية العميل والدور محفوظة عند التجميع. صلاحيات الإسناد والإلغاء منفصلة. التشغيل من NextConfig: `bash harran.edu.tr/NextRole/run.sh up -d --build`. 11 service tests and 41 shared frontend tests pass. Independent review pending.
