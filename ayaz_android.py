"""RustDesk 1.5.5 kaynagindan iki Android uygulamasi (AGPL-3.0):
teknisyen = sadece baglanan taraf; destek = musteri, sadece ekranini paylasan taraf (dokunma izni yok)."""
import io, pathlib, re, shutil, subprocess, sys
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
M = pathlib.Path(__file__).resolve().parent
DESTEK = {'teknisyen': False, 'destek': True}[sys.argv[1]]
AD = 'Ayaz Bilişim Destek' if DESTEK else 'Ayaz Bilişim Teknisyen'
ZEMIN, NOKTA = ('#E0602A', '#164A3C') if DESTEK else ('#164A3C', '#F0702F')
SUNUCU = '169.58.245.94:15116'
KEY = 'SOGdI0DiWpu0e7UvREwBD2m7esD8dYHKK0c7F1flzNM='

def d(yol, *ciftler):
    s = open(yol, encoding='utf-8').read()
    for a, b in ciftler:
        assert a in s, (yol, a)
        s = s.replace(a, b)
    open(yol, 'w', encoding='utf-8').write(s)

d('libs/hbb_common/src/config.rs',
  ('RwLock::new("RustDesk".to_owned())', 'RwLock::new("%s".to_owned())' % AD),
  ('&["rs-ny.rustdesk.com"]', f'&["{SUNUCU}"]'),
  ('OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=', KEY),
  ('HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
   'HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([("conn-type".to_owned(), "%s".to_owned())]));' % ('incoming' if DESTEK else 'outgoing')))
if DESTEK:
    d('libs/hbb_common/src/config.rs',
      ('OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
       'OVERWRITE_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([("enable-file-transfer".to_owned(), "N".to_owned()), ("enable-audio".to_owned(), "N".to_owned())]));'))
    # Mobil internette dogrudan baglanti takiliyor: her zaman kendi sunucumuzdan gec.
    d('src/rendezvous_mediator.rs', ('        let relay = local_proxy || ph.force_relay;\n', '        let relay = true;\n'))
d('src/common.rs', ('    crate::get_custom_rendezvous_server(get_option("custom-rendezvous-server")).is_empty()\n', '    false\n'))

A = 'flutter/android/app/src/main/'
# Telefonu kontrol ettiren servis ve acilista baslama cikarilir.
s = open(A + 'AndroidManifest.xml', encoding='utf-8').read()
s, n1 = re.subn(r'\s*<service\s+android:name="\.InputService".*?</service>', '', s, flags=re.S)
s, n2 = re.subn(r'\s*<receiver\s+android:name="\.BootReceiver".*?</receiver>', '', s, flags=re.S)
s, n3 = re.subn(r'\s*<uses-permission android:name="android\.permission\.RECEIVE_BOOT_COMPLETED" />', '', s)
assert (n1, n2, n3) == (1, 1, 1)
if DESTEK:
    s, n = re.subn(r'\s*<uses-permission android:name="android\.permission\.SYSTEM_ALERT_WINDOW" />', '', s)
    s, m = re.subn(r'\s*<service\s+android:name="\.FloatingWindowService".*?/>', '', s, flags=re.S)
    assert (n, m) == (1, 1)
s = s.replace('android:label="RustDesk"', f'android:label="{AD}"').replace('android:scheme="rustdesk"', 'android:scheme="%s"' % ('ayazdestek' if DESTEK else 'ayazteknisyen'))
open(A + 'AndroidManifest.xml', 'w', encoding='utf-8').write(s)
d(A + 'res/values/strings.xml', ('<string name="app_name">RustDesk<', f'<string name="app_name">{AD}<'))
d(A + 'res/values/ic_launcher_background.xml', ('#ffffff', ZEMIN))
d(A + 'kotlin/com/carriez/flutter_hbb/MainService.kt', ('DEFAULT_NOTIFY_TITLE = "RustDesk"', f'DEFAULT_NOTIFY_TITLE = "{AD}"'), ('"RustDesk Service"', f'"{AD}"'))
d('flutter/android/app/build.gradle', ('applicationId "com.carriez.flutter_hbb"', 'applicationId "com.ayaz.%s"' % ('destek' if DESTEK else 'teknisyen')))
d('flutter/android/gradle.properties', ('-Xmx1024M', '-Xmx3g'))

F = 'flutter/lib/'
d(F + 'common.dart', ('0xFF0071FF', '0xFF1F7A5C'), ('0x770071FF', '0x771F7A5C'), ('0xAA0071FF', '0xAA1F7A5C'), ('0xFF2C8CFF', '0xFF1F7A5C'), ('primary: Colors.blue', 'primary: Color(0xFF1F7A5C)'))
d(F + 'mobile/pages/settings_page.dart',
  ("Text('Version: $version'),", "Text('Ayaz Bilişim\\n0850 840 80 69'),\n        Text('Version: $version'),\n        Text('AGPL-3.0 lisanslı RustDesk\\nkaynak kodundan değiştirilmiştir.'),"),
  ("const url = 'https://rustdesk.com/';", "const url = 'https://ayazhosting.com.tr/';"), ("Text('rustdesk.com',", "Text('ayazhosting.com.tr',"))

if DESTEK:
    d(F + 'mobile/pages/home_page.dart',
      ('_chatPageTabIndex = _pages.length;', '_chatPageTabIndex = _pages.length + 1;'),
      ('[ChatPage(type: ChatPageType.mobileMain), ServerPage()]', '[ServerPage(), ChatPage(type: ChatPageType.mobileMain)]'))
    # Musteri ekrani: tek dugme, tek izin.
    y = F + 'mobile/pages/server_page.dart'
    s = open(y, encoding='utf-8').read()
    a = s.index('          PermissionRow(\n            translate("Input Control"),')
    b = s.index('        ]));\n', a)
    s = s[:a] + s[b:]
    s = s.replace('                        const PermissionChecker(),\n', '''                        const PermissionChecker(),
                        PaddingCard(
                            title: 'Destek hattı',
                            titleIcon: const Icon(Icons.phone),
                            child: const Text(
                                'Ayaz Bilişim\\n0850 840 80 69\\n\\nKimliği sadece Ayaz Bilişim çalışanına söyleyin. İşiniz bitince servisi durdurun.')),
''')
    open(y, 'w', encoding='utf-8').write(s)
    y = F + 'models/server_model.dart'
    s = open(y, encoding='utf-8').read()
    s, n = re.subn(r"      if \(isAndroid\) \{\n        try \{\n          await AndroidDocuments\.requireLogFolder.*?\n        \}\n      \}\n", '', s, flags=re.S)
    s, m = re.subn(r"      if \(bind\.mainGetLocalOption\(key: kOptionDisableFloatingWindow\) != 'Y'\) \{\n.*?\n      \}\n", '', s, flags=re.S)
    assert (n, m) == (1, 1), (n, m)
    open(y, 'w', encoding='utf-8').write(s)
    d(A + 'kotlin/com/carriez/flutter_hbb/MainActivity.kt', ('val disableFloatingWindow = FFI.getLocalOption("disable-floating-window") == "Y"', 'val disableFloatingWindow = true'))
d('src/lang/tr.rs', ('"Bağlanıyı kes"', '"Bağlantıyı kes"'))

def harf(boy, oran, zemin=None, yuvarlak=False, nokta=NOKTA):
    b = boy * 4
    g = Image.new('RGBA', (b, b), (0, 0, 0, 0)); c = ImageDraw.Draw(g)
    if zemin:
        c.ellipse((0, 0, b - 1, b - 1), fill=zemin) if yuvarlak else c.rounded_rectangle((0, 0, b - 1, b - 1), b // 5, fill=zemin)
    k = b * oran / 100; o = (b - 100 * k) / 2
    c.polygon([(o + x * k, o + y * k) for x, y in ((50, 18), (80, 82), (65, 82), (50, 49), (35, 82), (20, 82))], fill='#fff')
    c.ellipse([o + v * k for v in (42, 66, 58, 82)], fill=nokta)
    return g.resize((boy, boy), Image.LANCZOS)
for k, c in dict(mdpi=1, hdpi=1.5, xhdpi=2, xxhdpi=3, xxxhdpi=4).items():
    r = A + f'res/mipmap-{k}/'
    harf(int(48 * c), .8, ZEMIN).save(r + 'ic_launcher.png')
    harf(int(48 * c), .7, ZEMIN, True).save(r + 'ic_launcher_round.png')
    harf(int(108 * c), .5).save(r + 'ic_launcher_foreground.png')
    harf(int(24 * c), 1, nokta='#fff').save(r + 'ic_stat_logo.png')
shutil.copy(M / 'icon.svg', 'flutter/assets/icon.svg')
# Eski yeniden baglanma sayaci, elle yeniden baglaninca iptal edilmiyor ve canli baglantiyi kapatiyordu.
d('flutter/lib/models/model.dart',
  ("""    _cancelPendingMonitorRestore();
    bind.sessionReconnect(sessionId: sessionId, forceRelay: forceRelay);
""", """    _cancelPendingMonitorRestore();
    _timer?.cancel();
    _timer = null;
    bind.sessionReconnect(sessionId: sessionId, forceRelay: forceRelay);
"""))
print('TAMAM', AD)
