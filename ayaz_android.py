"""RustDesk 1.5.5 kaynagindan 'Ayaz Bilisim Teknisyen' Android uygulamasi: sadece baglanan taraf. (AGPL-3.0)"""
import io, pathlib, re, shutil, subprocess, sys
from PIL import Image, ImageDraw
sys.stdout.reconfigure(encoding='utf-8')
M = pathlib.Path(__file__).resolve().parent
AD = 'Ayaz Bilişim Teknisyen'
SUNUCU = '169.58.245.94:15116'
KEY = 'SOGdI0DiWpu0e7UvREwBD2m7esD8dYHKK0c7F1flzNM='

def d(yol, *ciftler):
    s = open(yol, encoding='utf-8').read()
    for a, b in ciftler:
        assert a in s, (yol, a)
        s = s.replace(a, b)
    open(yol, 'w', encoding='utf-8').write(s)

d('libs/hbb_common/src/config.rs',
  ('RwLock::new("RustDesk".to_owned())', 'RwLock::new("AyazTeknisyen".to_owned())'),
  ('&["rs-ny.rustdesk.com"]', f'&["{SUNUCU}"]'),
  ('OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=', KEY),
  ('HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
   'HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([("conn-type".to_owned(), "outgoing".to_owned())]));'))
d('src/common.rs', ('    crate::get_custom_rendezvous_server(get_option("custom-rendezvous-server")).is_empty()\n', '    false\n'))

A = 'flutter/android/app/src/main/'
# Bu uygulamaya kimse baglanamaz: telefonu kontrol ettiren servis ve acilista baslama cikarilir.
s = open(A + 'AndroidManifest.xml', encoding='utf-8').read()
s, n1 = re.subn(r'\s*<service\s+android:name="\.InputService".*?</service>', '', s, flags=re.S)
s, n2 = re.subn(r'\s*<receiver\s+android:name="\.BootReceiver".*?</receiver>', '', s, flags=re.S)
s, n3 = re.subn(r'\s*<uses-permission android:name="android\.permission\.RECEIVE_BOOT_COMPLETED" />', '', s)
assert (n1, n2, n3) == (1, 1, 1)
s = s.replace('android:label="RustDesk"', f'android:label="{AD}"').replace('android:scheme="rustdesk"', 'android:scheme="ayazteknisyen"')
open(A + 'AndroidManifest.xml', 'w', encoding='utf-8').write(s)
d(A + 'res/values/strings.xml', ('<string name="app_name">RustDesk<', f'<string name="app_name">{AD}<'))
d(A + 'res/values/ic_launcher_background.xml', ('#ffffff', '#164A3C'))
d(A + 'kotlin/com/carriez/flutter_hbb/MainService.kt', ('DEFAULT_NOTIFY_TITLE = "RustDesk"', f'DEFAULT_NOTIFY_TITLE = "{AD}"'), ('"RustDesk Service"', f'"{AD}"'))
d('flutter/android/app/build.gradle', ('applicationId "com.carriez.flutter_hbb"', 'applicationId "com.ayaz.teknisyen"'))
d('flutter/android/gradle.properties', ('-Xmx1024M', '-Xmx3g'))

F = 'flutter/lib/'
d(F + 'common.dart', ('0xFF0071FF', '0xFF1F7A5C'), ('0x770071FF', '0x771F7A5C'), ('0xAA0071FF', '0xAA1F7A5C'), ('0xFF2C8CFF', '0xFF1F7A5C'))
d(F + 'mobile/pages/settings_page.dart',
  ("Text('Version: $version'),", "Text('Ayaz Bilişim\\n0850 840 80 69'),\n        Text('Version: $version'),\n        Text('AGPL-3.0 lisanslı RustDesk\\nkaynak kodundan değiştirilmiştir.'),"),
  ("const url = 'https://rustdesk.com/';", "const url = 'https://ayazhosting.com.tr/';"), ("Text('rustdesk.com',", "Text('ayazhosting.com.tr',"))

def harf(boy, oran, zemin=None, yuvarlak=False, nokta='#F0702F'):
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
    harf(int(48 * c), .8, '#164A3C').save(r + 'ic_launcher.png')
    harf(int(48 * c), .7, '#164A3C', True).save(r + 'ic_launcher_round.png')
    harf(int(108 * c), .5).save(r + 'ic_launcher_foreground.png')
    harf(int(24 * c), 1, nokta='#fff').save(r + 'ic_stat_logo.png')
shutil.copy(M / 'icon.svg', 'flutter/assets/icon.svg')
print('TAMAM', AD)
