# Orbis F-501

مشروع Homebrew لـ PS4 يهدف إلى تشغيل واجهة OrbisShell من الرابط:

`https://z8d7ntzhfr-dotcom.github.io/OrbisShell/`

يستدعي `src/main.c` متصفح النظام لفتح الرابط مباشرةً. ويُضمّن `assets/launch.html` داخل الحزمة كصفحة موارد، لكنه ليس بديلاً تلقائياً إذا تعذر تشغيل متصفح النظام.

## المطلوبات

- OpenOrbis PS4 Toolchain، وGNU Make وPython 3 وClang وLLD.
- تستخدم GitHub Actions حاوية OpenOrbis الرسمية `openorbisofficial/toolchain:latest`.
- ينشئ `PkgTool.Core` حزمة Homebrew غير موقّعة تجارياً؛ يلزم PS4 معدّل لتثبيتها. لا يحتاج المشروع إلى مفاتيح توقيع خاصة ولا يضمّنها.

## البناء المحلي

حدّد مسار Toolchain، مثلاً. بناء الحزمة محلياً يتطلب أيضاً متطلبات تشغيل `PkgTool.Core`؛ في حال غياب مكتبات .NET/ICU المناسبة، شغّل خطوات التغليف عبر حاوية OpenOrbis المستخدمة في Actions.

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
- `make prepare-package`: إنشاء SELF، والتحقق من بنية eboot والبيانات، ثم تجهيز GP4.
- `make package`: لا ينشئ `.pkg` إلا بعد نجاح فحوص SELF وSFO وicon وGP4، ثم يتحقق من الحزمة بواسطة `PkgTool.Core pkg_validate`.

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

شغّل `.github/workflows/build-pkg.yml` عبر Push أو `workflow_dispatch`. يبني Workflow باستخدام OpenOrbis `create-fself` و`create-gp4` و`PkgTool.Core`، ويشغّل فحوص SELF وSFO قبل التغليف، ثم `pkg_validate` على الناتج.

- عند نجاح كل الفحوص، يرفع Artifact باسم `Orbis-F-501-verified-package`.
- عند فشل أداة أو فحص، لا يرفع `.pkg` كحزمة موثوقة؛ يرفع المتاح باسم `Orbis-F-501-unverified-or-fallback`.
- لا يعني تحقق بنية PKG أن التطبيق اختُبر على جهاز PS4 فعلي.

محتوى Artifact الحزمة الموثقة:

- `dist/EP9000-ORBF00501_00-ORBISF5010000000.pkg`
- `dist/Orbis-F-501/Orbis-F-501.gp4`
- `eboot.bin`
- `sce_sys/param.sfo`
- `sce_sys/icon0.png`

Artifact الـfallback يحتوي ملفات المصدر وملفات `dist/` وmetadata المتاحة، لكنه ليس بديلاً عن حزمة تم اجتياز التحقق منها.

## النقل والتثبيت

1. نزّل Artifact من GitHub Actions أو نفّذ البناء والتغليف محلياً.
2. ضع ملف `.pkg` الناتج في فلاشة بصيغة FAT32 أو exFAT.
3. أدخل PS4 المعدّل إلى `Settings` ثم `Debug Settings` إن كانت متوفرة.
4. افتح `Game/Package Installer` أو `Package Installer` واتبع معالج التثبيت.
5. شغّل التطبيق باسمه **Orbis F-501** من شاشة المكتبة. Title ID هو `ORBF00501`. المتصفح أو واجهة Fallback تعتمد على إمكانات WebBrowser المتاحة في Firmware.

### تحذير

- هذه العملية تخص PS4 معدلاً ولا تعمل كإجراء قياسي على أجهزة PS4 غير معدلة.
- لا تُضمّن أدوات `fself` أو إنشاء `.pkg` في ملفات المشروع؛ يستخدمها Workflow من حاوية OpenOrbis الرسمية. محلياً يلزم توفير Toolchain متوافق.
- التحقق الآلي يفحص SELF وPKG وبيانات SFO، لكنه لا يستبدل اختبار التشغيل على Firmware الجهاز المستهدف.
- لا توجد روابط تنزيل أو أوامر مزيفة لأدوات مفقودة؛ استخدم فقط Toolchain وأدوات التغليف التي تتوفر قانونياً ضمن بيئة التطوير الخاصة بك.
