"""Build the multi edition's smali hooks and Java language helper."""
import hashlib
import re
import struct
import subprocess
import zipfile
import zlib
from pathlib import Path

APKTOOL = Path("D:/Torotic/PC/PVZ/pvz-hybrid-classic-workspace/tools/apktool.jar")
ANDROID_SDK = Path("D:/LDHeagon/tools/android-sdk")
BUILD_TOOLS = ANDROID_SDK / "build-tools/34.0.0"
PACKAGE = "io/github/wszqkzqk/pvzportable"
BOOTSTRAP = f"L{PACKAGE}/ResourceBootstrapActivity;"
BUNDLED = f"L{PACKAGE}/BundledResources;"
HELPER = f"L{PACKAGE}/MultiLanguage;"
CONTEXT = "Landroid/content/Context;"
ACTIVITY = "Landroid/app/Activity;"
FILE = "Ljava/io/File;"
PREPARE_ARGS = f"{FILE}Ljava/lang/String;L{PACKAGE}/BundledResources$Source;L{PACKAGE}/BundledResources$Progress;"


JAVA_SOURCE = r"""
package io.github.wszqkzqk.pvzportable;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.os.Process;
import android.util.Log;
import android.widget.Toast;
import dalvik.system.BaseDexClassLoader;
import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public final class MultiLanguage {
    private static final String[] CODES = {"vi", "en", "cn"};
    private static final String TAG = "ShenrenLang";
    private static volatile String runningLanguage;
    private static volatile Activity activeActivity;
    private static Activity closingActivity;
    private static boolean pickerOpen;

    public static final class RestartActivity extends Activity {
        @Override
        protected void onCreate(Bundle savedInstanceState) {
            super.onCreate(savedInstanceState);
            Intent intent = getIntent();
            int mainPid = intent != null ? intent.getIntExtra("main_pid", 0) : 0;
            @SuppressWarnings("deprecation")
            Intent next = intent != null ? intent.getParcelableExtra("next_intent") : null;
            if (mainPid > 0 && mainPid != Process.myPid()) {
                Process.killProcess(mainPid);
            }
            new Handler(Looper.getMainLooper()).postDelayed(() -> {
                if (next != null) {
                    next.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
                    startActivity(next);
                    overridePendingTransition(0, 0);
                }
                finishAndRemoveTask();
                overridePendingTransition(0, 0);
                Process.killProcess(Process.myPid());
            }, 150L);
        }
    }

    private MultiLanguage() {}

    private static SharedPreferences preferences(Context context) {
        return context.getSharedPreferences("pvz_shenren_lang", Context.MODE_PRIVATE);
    }

    private static int index(String lang) {
        for (int i = 0; i < CODES.length; i++) {
            if (CODES[i].equals(lang)) return i;
        }
        return -1;
    }

    private static String selected(Context context) {
        String lang = preferences(context).getString("lang", "");
        return index(lang) >= 0 ? lang : null;
    }

    private static String defaultLanguage() {
        String locale = Locale.getDefault().getLanguage();
        if ("vi".equals(locale)) return "vi";
        if ("zh".equals(locale)) return "cn";
        return "en";
    }

    private static String language(Context context) {
        String running = runningLanguage;
        if (running != null) return running;
        String saved = selected(context);
        return saved != null ? saved : defaultLanguage();
    }

    public static boolean needsPicker(Activity activity) {
        if (selected(activity) == null) store(activity, defaultLanguage());
        return false;
    }

    private static boolean store(Activity activity, String lang) {
        if (preferences(activity).edit().putString("lang", lang).commit()) return true;
        Toast.makeText(activity, "Could not save language", Toast.LENGTH_LONG).show();
        return false;
    }

    public static String[] libraries(Context context) {
        runningLanguage = language(context);
        return new String[] {"SDL2", libraryName(context), "heagon_shenren_lang"};
    }

    public static void onGameLibrariesLoaded(Activity activity) {
        activeActivity = activity;
        String lang = language(activity);
        String next;
        String label;
        switch (lang) {
            case "vi":
                next = "en";
                label = "Ng\u00f4n ng\u1eef: Ti\u1ebfng Vi\u1ec7t";
                break;
            case "cn":
                next = "vi";
                label = "\u8bed\u8a00\uff1a\u7b80\u4f53\u4e2d\u6587";
                break;
            default:
                next = "cn";
                label = "Language: English";
                break;
        }
        nativeInitLangMenu(lang, next, label, mainSharedObject(activity));
    }

    private static native void nativeInitLangMenu(
        String currentLang, String nextLang, String buttonLabel, String mainLibPath);

    public static void switchLanguageFromGame(String nextLang) {
        Activity activity = activeActivity;
        if (activity != null) activity.runOnUiThread(() -> showLanguagePickerOnUiThread(activity));
    }

    private static void showLanguagePickerOnUiThread(Activity activity) {
        if (activity != activeActivity || activity.isFinishing() || closingActivity != null || pickerOpen) return;
        final String current = language(activity);
        final String[] codes = {"cn", "en", "vi"};
        final String[] rawLabels = {"\u7b80\u4f53\u4e2d\u6587", "English", "Ti\u1ebfng Vi\u1ec7t"};
        final String[] items = new String[3];
        for (int i = 0; i < 3; i++) {
            items[i] = codes[i].equals(current) ? rawLabels[i] + " \u2713" : rawLabels[i];
        }
        String title = "cn".equals(current) ? "\u9009\u62e9\u8bed\u8a00"
                : ("vi".equals(current) ? "Ch\u1ecdn ng\u00f4n ng\u1eef" : "Select Language");
        String cancel = "cn".equals(current) ? "\u53d6\u6d88"
                : ("vi".equals(current) ? "H\u1ee7y" : "Cancel");
        pickerOpen = true;
        final boolean[] advancing = {false};
        AlertDialog dialog = new AlertDialog.Builder(activity, android.R.style.Theme_DeviceDefault_Dialog_Alert)
                .setTitle(title)
                .setItems(items, (d, which) -> {
                    if (which < 0 || which >= codes.length) return;
                    if (codes[which].equals(current)) {
                        d.dismiss();
                        return;
                    }
                    advancing[0] = true;
                    showConfirmDialogOnUiThread(activity, current, codes[which], rawLabels[which]);
                })
                .setNegativeButton(cancel, (d, w) -> d.dismiss())
                .create();
        dialog.setOnDismissListener(d -> {
            if (!advancing[0]) pickerOpen = false;
        });
        dialog.show();
    }

    private static void showConfirmDialogOnUiThread(
            Activity activity, String current, String targetCode, String targetLabel) {
        if (activity != activeActivity || activity.isFinishing() || closingActivity != null) {
            pickerOpen = false;
            return;
        }
        String title = "cn".equals(current) ? "\u786e\u8ba4\u5207\u6362\u8bed\u8a00"
                : ("vi".equals(current) ? "X\u00e1c nh\u1eadn \u0111\u1ed5i ng\u00f4n ng\u1eef" : "Confirm Language Switch");
        String message = "cn".equals(current)
                ? "\u5207\u6362\u5230 " + targetLabel + "\uff1f\u6e38\u620f\u5c06\u81ea\u52a8\u91cd\u542f\u3002"
                : ("vi".equals(current)
                ? "Chuy\u1ec3n sang " + targetLabel + "? Game s\u1ebd t\u1ef1 kh\u1edfi \u0111\u1ed9ng l\u1ea1i."
                : "Switch to " + targetLabel + "? The game will restart automatically.");
        String positive = "cn".equals(current) ? "\u786e\u8ba4"
                : ("vi".equals(current) ? "X\u00e1c nh\u1eadn" : "Confirm");
        String negative = "cn".equals(current) ? "\u53d6\u6d88"
                : ("vi".equals(current) ? "H\u1ee7y" : "Cancel");
        AlertDialog dialog = new AlertDialog.Builder(activity, android.R.style.Theme_DeviceDefault_Dialog_Alert)
                .setTitle(title)
                .setMessage(message)
                .setPositiveButton(positive, (d, w) -> switchOnUiThread(activity, targetCode))
                .setNegativeButton(negative, (d, w) -> d.dismiss())
                .create();
        dialog.setOnDismissListener(d -> pickerOpen = false);
        dialog.show();
    }

    private static void switchOnUiThread(Activity activity, String nextLang) {
        if (activity != activeActivity || activity.isFinishing() || closingActivity != null
                || index(nextLang) < 0 || nextLang.equals(language(activity))) return;

        Intent launch = activity.getPackageManager().getLaunchIntentForPackage(activity.getPackageName());
        if (launch == null) {
            Log.e(TAG, "Could not resolve the launcher activity");
            return;
        }
        launch.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        if (!store(activity, nextLang)) return;

        closingActivity = activity;
        Intent trampoline = new Intent(activity, RestartActivity.class);
        trampoline.putExtra("main_pid", Process.myPid());
        trampoline.putExtra("next_intent", launch);
        trampoline.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_MULTIPLE_TASK | Intent.FLAG_ACTIVITY_NO_ANIMATION);
        try {
            activity.startActivity(trampoline);
            activity.overridePendingTransition(0, 0);
            activity.finish();
        } catch (RuntimeException error) {
            Log.e(TAG, "Foreground relaunch failed", error);
            closingActivity = null;
        }
    }

    public static void afterDestroy(Activity activity) {
        if (activity == activeActivity) activeActivity = null;
        if (activity == closingActivity) closingActivity = null;
    }

    private static String libraryName(Context context) {
        String lang = language(context);
        return "en".equals(lang) || "vi".equals(lang) ? "main_" + lang : "main";
    }

    public static String mainSharedObject(Context context) {
        // Hand SDL the same APK entry or extracted path used by System.loadLibrary.
        String path = ((BaseDexClassLoader) context.getClassLoader()).findLibrary(libraryName(context));
        if (path == null) throw new UnsatisfiedLinkError("Missing SDL entry library: " + libraryName(context));
        return path;
    }

    public static File resourceRoot(Context context) {
        String lang = language(context);
        if (lang == null) return null;
        String key = lang;
        if ("en".equals(lang)) key += "-@EN_SHA@";
        if ("vi".equals(lang)) key += "-@VI_SHA@";
        File base = context.getExternalFilesDir(null);
        if (base == null) base = context.getFilesDir();
        return new File(base, "shenren-resources/" + key);
    }

    public static void overlay(Context context, File staging) throws IOException {
        String lang = language(context);
        if ("cn".equals(lang)) return;
        String root = staging.getCanonicalPath() + File.separator;
        Set<String> seen = new HashSet<>();
        byte[] buffer = new byte[65536];
        try (ZipInputStream zip = new ZipInputStream(new BufferedInputStream(
                context.getAssets().open("lang_" + lang + ".zip")))) {
            for (ZipEntry entry; (entry = zip.getNextEntry()) != null; zip.closeEntry()) {
                String path = entry.getName();
                File file = new File(staging, path);
                boolean viAtlas = "vi".equals(lang) && path.matches("data/[A-Za-z0-9]+-vi\\.png");
                if (entry.isDirectory() || !seen.add(path) || (!file.isFile() && !viAtlas)
                        || !file.getCanonicalPath().startsWith(root)) {
                    throw new IOException("Invalid language overlay entry: " + path);
                }
                try (FileOutputStream output = new FileOutputStream(file)) {
                    for (int count; (count = zip.read(buffer)) != -1;) {
                        output.write(buffer, 0, count);
                    }
                }
            }
        }
        int expectedEntries = "vi".equals(lang) ? @VI_ENTRY_COUNT@ : 64;
        if (seen.size() != expectedEntries || !seen.contains("properties/LawnStrings.txt")
                || !seen.contains("font/Unicode.png") || !seen.contains("font/Unicode.txt")) {
            throw new IOException("Incomplete language overlay: " + lang);
        }
    }
}
"""


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Unexpected upstream smali hook: {old!r}")
    return text.replace(old, new, 1)


def edit_method(text, declaration, edit):
    pattern = re.compile(r"(?ms)^\.method " + re.escape(declaration) + r"\n(.*?)^\.end method$")
    match = pattern.search(text)
    if match is None:
        raise ValueError(f"Missing upstream method: {declaration}")
    return text[:match.start(1)] + edit(match[1]) + text[match.end(1):]


def patch_smali(directory, base_sha):
    package = directory / PACKAGE
    bootstrap = package / "ResourceBootstrapActivity.smali"
    bundled = package / "BundledResources.smali"
    game = package / "PvZPortableActivity.smali"
    sdl = directory / "org/libsdl/app/SDLActivity.smali"

    prepare = f"invoke-direct {{p0}}, {BOOTSTRAP}->prepare()V"
    source = bootstrap.read_text(encoding="utf-8")
    source, count = re.subn(r"28265e52f07c4b2f29172753bfd035e2b39122a024fbc561ba515ee86b7086f9", base_sha, source)
    if count != 3:
        raise ValueError(f"Expected archive digests in the upstream resolver, worker and diagnostic, found {count}")
    source = edit_method(source, "public onCreate(Landroid/os/Bundle;)V", lambda body: replace_once(
        body, f"    {prepare}",
        f"    invoke-static {{p0}}, {HELPER}->needsPicker({ACTIVITY})Z\n    {prepare}",
    ))
    resolve = f"static resolveResources({CONTEXT}){FILE}"
    source = edit_method(source, resolve, lambda _: f"""    .registers 3
    invoke-static {{p0}}, {HELPER}->resourceRoot({CONTEXT}){FILE}
    move-result-object v0
    if-eqz v0, :missing
    const-string v1, "{base_sha}"
    invoke-static {{v0, v1}}, {BUNDLED}->directory({FILE}Ljava/lang/String;){FILE}
    move-result-object v0
    invoke-static {{v0}}, {BUNDLED}->ready({FILE})Z
    move-result v1
    if-nez v1, :done
    :missing
    const/4 v0, 0x0
    :done
    return-object v0
""")
    source = replace_once(source, f".method {resolve}", f".method public {resolve}")
    # The worker has eight locals and one parameter. Reserve v8..v12 for
    # the five call arguments, keeping the receiver in p0 (now v13).
    source = edit_method(source, f"synthetic lambda$prepare$6${PACKAGE.replace('/', '-')}-ResourceBootstrapActivity()V",
        lambda body: replace_once(
            replace_once(
                replace_once(body, ".locals 8\n", ".locals 13\n") if ".locals 8\n" in body else replace_once(body, ".registers 9\n", ".registers 14\n"),
                f"invoke-virtual {{p0, v2}}, {BOOTSTRAP}->getExternalFilesDir(Ljava/lang/String;){FILE}\n\n    move-result-object v5",
                f"invoke-static {{p0}}, {HELPER}->resourceRoot({CONTEXT}){FILE}\n\n    move-result-object v5"),
            f"    invoke-static {{v5, v0, v6, v7}}, {BUNDLED}->prepare({PREPARE_ARGS}){FILE}",
            f"""    move-object v8, v5
    move-object v9, v0
    move-object v10, v6
    move-object v11, v7
    move-object v12, p0
    invoke-static/range {{v8 .. v12}}, {BUNDLED}->prepare({PREPARE_ARGS}{CONTEXT}){FILE}""",
        ))
    bootstrap.write_text(source, encoding="utf-8")

    source = bundled.read_text(encoding="utf-8")
    declaration = f"static declared-synchronized prepare({PREPARE_ARGS}){FILE}"
    check = f"    invoke-static {{v5}}, L{PACKAGE}/GameResources;->isReady({FILE})Z"
    source = edit_method(source, declaration, lambda body: replace_once(
        body if ".locals 19" in body else replace_once(body, ".registers 23", ".registers 24"), check,
        f"    move-object/from16 v2, p4\n    invoke-static {{v2, v5}}, {HELPER}->overlay({CONTEXT}{FILE})V\n{check}",
    ))
    bundled.write_text(replace_once(source, declaration,
        f"static declared-synchronized prepare({PREPARE_ARGS}{CONTEXT}){FILE}"), encoding="utf-8")

    source = game.read_text(encoding="utf-8")
    source = edit_method(source, "protected getLibraries()[Ljava/lang/String;", lambda _: f"""    .registers 2
    invoke-static {{p0}}, {HELPER}->libraries({CONTEXT})[Ljava/lang/String;
    move-result-object v0
    return-object v0
""")
    destroy = "    invoke-super {p0}, Lorg/libsdl/app/SDLActivity;->onDestroy()V"
    source = replace_once(source, destroy, f"{destroy}\n    invoke-static {{p0}}, {HELPER}->afterDestroy({ACTIVITY})V")
    game.write_text(source + f"""
.method protected getMainSharedObject()Ljava/lang/String;
    .registers 2
    invoke-static {{p0}}, {HELPER}->mainSharedObject({CONTEXT})Ljava/lang/String;
    move-result-object v0
    return-object v0
.end method
""", encoding="utf-8")

    # Exported direct game entry still calls Activity.onCreate before redirecting.
    # Keep that path from loading SDL before bootstrap has prepared the resources.
    create = f"    invoke-super {{p0, p1}}, {ACTIVITY}->onCreate(Landroid/os/Bundle;)V"
    content = "    invoke-virtual {p0, p1}, Lorg/libsdl/app/SDLActivity;->setContentView(Landroid/view/View;)V"
    source = edit_method(sdl.read_text(encoding="utf-8"), "protected onCreate(Landroid/os/Bundle;)V",
        lambda body: replace_once(replace_once(body, create, f"""{create}
    invoke-static {{p0}}, {BOOTSTRAP}->resolveResources({CONTEXT}){FILE}
    move-result-object v0
    if-nez v0, :multi_load_sdl
    const/4 v0, 0x1
    sput-boolean v0, Lorg/libsdl/app/SDLActivity;->mBrokenLibraries:Z
    return-void
    :multi_load_sdl"""), content,
        f"    invoke-static {{p0}}, {HELPER}->onGameLibrariesLoaded({ACTIVITY})V\n{content}"))
    sdl.write_text(source, encoding="utf-8")


def verify_dex(data):
    if (not data.startswith(b"dex\n") or len(data) != struct.unpack_from("<I", data, 32)[0]
            or data[12:32] != hashlib.sha1(data[32:]).digest()
            or struct.unpack_from("<I", data, 8)[0] != zlib.adler32(data[12:])):
        raise ValueError("Invalid compiled DEX header or checksum")


def build_multi_dex(source_apk, java_exe, temp_dir, base_sha, overlay_shas, vi_entry_count):
    scratch = Path(temp_dir)
    decoded = scratch / "decoded"
    framework = scratch / "framework"
    apktool = [java_exe, "-jar", str(APKTOOL)]
    subprocess.run([*apktool, "d", "-r", "--no-assets", "-p", str(framework),
                    "-o", str(decoded), source_apk], check=True)
    patch_smali(decoded / "smali", base_sha)
    subprocess.run([*apktool, "b", "--no-apk", "-p", str(framework), str(decoded)], check=True)
    primary = (decoded / "build/apk/classes.dex").read_bytes()

    java_file = scratch / "MultiLanguage.java"
    classes = scratch / "java-classes"
    classes.mkdir()
    java_file.write_text(JAVA_SOURCE.replace("@EN_SHA@", overlay_shas["en"])
                        .replace("@VI_SHA@", overlay_shas["vi"])
                        .replace("@VI_ENTRY_COUNT@", str(vi_entry_count)), encoding="utf-8")
    android_jar = ANDROID_SDK / "platforms/android-34/android.jar"
    javac = Path(java_exe).with_name("javac.exe")
    subprocess.run([str(javac), "--release", "8", "-encoding", "UTF-8", "-classpath",
                    str(android_jar), "-d", str(classes), str(java_file)], check=True)
    dex_zip = scratch / "helper.zip"
    subprocess.run([java_exe, "-cp", str(BUILD_TOOLS / "lib/d8.jar"), "com.android.tools.r8.D8",
                    "--release", "--min-api", "24", "--lib", str(android_jar),
                    "--output", str(dex_zip), *map(str, sorted(classes.rglob("*.class")))], check=True)
    with zipfile.ZipFile(dex_zip) as archive:
        if archive.namelist() != ["classes.dex"]:
            raise ValueError(f"Expected one helper DEX, got {archive.namelist()}")
        secondary = archive.read("classes.dex")
    for dex in (primary, secondary):
        verify_dex(dex)
    print("DEX verified: patched classes.dex and Java/D8 classes2.dex")
    return primary, secondary
