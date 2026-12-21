# Orbis F-501

مشروع Homebrew لـ PS4 يهدف إلى تشغيل واجهة OrbisShell من الرابط:

`https://z8d7ntzhfr-dotcom.github.io/OrbisShell/`

يسجّل الملف `src/main.c` الرابط ويحاول فتح متصفح النظام إن كان مُعرّفاً في Toolchain. كما يتضمن `assets/launch.html` واجهة إعادة توجيه احتياطية، ويُنسخ عند إنشاء حزمة الملفات الجاهزة.

## المطلوبات

- OpenOrbis PS4 Toolchain، وGNU Make وPython 3 وClang وLLD.
- تستخدم GitHub Actions حاوية OpenOrbis الرسمية `openorbisofficial/toolchain:latest`.
- ينشئ `PkgTool.Core` حزمة Homebrew غير موقّعة تجارياً؛ يلزم PS4 معدّل لتثبيتها. لا يحتاج المشروع إلى مفاتيح توقيع خاصة ولا يضمّنها.

## البناء المحلي

حدّد مسار Toolchain، مثلاً:

```sh
export OO_PS4_TOOLCHAIN=/path/to/openorbis
make clean
make verify
make package
```

الأوامر الأساسية:

- `make host`: اختبار تجميع المصدر على نظام مضيف بلا Toolchain PS4.
- `make eboot`: إنشاء `eboot.bin` باستخدام `create-fself` الرسمي.
- `make verify`: التحقق من `sce_sys/param.sfo` و`sce_sys/icon0.png`.
- `make package`: إنشاء `dist/Orbis-F-501/` وملف GP4 ثم محاولة بناء `.pkg` باستخدام `create-gp4` و`PkgTool.Core`.

مجلد الحزمة جاهز من:

```text
dist/Orbis-F-501/
├── eboot.bin
├── app0/index.html
└── sce_sys/
    ├── param.sfo
    └── icon0.png
```

## GitHub Actions

شغّل `.github/workflows/build-pkg.yml` عبر Push أو `workflow_dispatch`. يستخدم Workflow حاوية OpenOrbis الموثقة ويحاول بناء `eboot.bin` وملف `.pkg`. في نهاية التشغيل:

- يرفع Artifact باسم `Orbis-F-501-Package-Ready`.
- يكتب ملخصاً يوضح إذا أُنتج `eboot.bin` و/أو `.pkg`. عند فشل البناء، يرفع ملفات المشروع وملفات metadata وواجهة HTML الجاهزة مع سبب متابعة التغليف محلياً.

مخرجات الـArtifact الدقيقة موضحة أدناه:

- `Makefile`, `README.md`
- `src/main.c`
- `scripts/create_param_sfo.py`, `scripts/ensure_gp4_dirs.py`, `scripts/generate_icon.py`, `scripts/validate_assets.py`
- `assets/launch.html`
- `sce_sys/param.sfo`, `sce_sys/icon0.png`
- `dist/Orbis-F-501/app0/index.html` و`dist/Orbis-F-501/sce_sys/{param.sfo,icon0.png}`؛ ويضاف `dist/Orbis-F-501/eboot.bin` عند نجاح إنشائه.
- `dist/Orbis-F-501/Orbis-F-501.gp4` إذا نجح إنشاء GP4.
- `dist/EP9000-ORBF00501_00-ORBISF5010000000.pkg` إذا نجح بناء الحزمة.
- `eboot.bin` في جذر الـArtifact عند نجاح `create-fself`.

## النقل والتثبيت

1. نزّل Artifact من GitHub Actions أو نفّذ البناء والتغليف محلياً.
2. ضع ملف `.pkg` الناتج في فلاشة بصيغة FAT32 أو exFAT.
3. أدخل PS4 المعدّل إلى `Settings` ثم `Debug Settings` إن كانت متوفرة.
4. افتح `Game/Package Installer` أو `Package Installer` واتبع معالج التثبيت.
5. شغّل التطبيق باسمه **Orbis F-501** من شاشة المكتبة. Title ID هو `ORBF00501`. المتصفح أو واجهة Fallback تعتمد على إمكانات WebBrowser المتاحة في Firmware.

### تحذير

- هذه العملية تخص PS4 معدلاً ولا تعمل كإجراء قياسي على أجهزة PS4 غير معدلة.
- لا تُضمّن أدوات `fself` أو إنشاء `.pkg` في ملفات المشروع؛ يستخدمها Workflow من حاوية OpenOrbis الرسمية. محلياً يلزم توفير Toolchain متوافق.
- لا توجد روابط تنزيل أو أوامر مزيفة لأدوات مفقودة؛ استخدم فقط Toolchain وأدوات التغليف التي تتوفر قانونياً ضمن بيئة التطوير الخاصة بك.
