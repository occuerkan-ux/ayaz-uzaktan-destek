"""RustDesk 1.5.5 kaynagina Ayaz Bilisim ayarlarini isler. Kullanim: python ayaz.py musteri|teknisyen|tek|store (AGPL-3.0)"""
import re, shutil, sys, pathlib
sys.stdout.reconfigure(encoding='utf-8')
MUSTERI = sys.argv[1] == 'musteri'
STORE = sys.argv[1] == 'store'  # Microsoft Store: tek program, yonetici izni istemez, kendini kurmaz
HIZLI = sys.argv[1] == 'hizli'  # once dogrudan baglanir, olmazsa kendiliginden sunucudan gecer
TEK = sys.argv[1] == 'tek' or STORE or HIZLI  # herkes icin: hem baglanir hem baglanilir
assert sys.argv[1] in ('musteri', 'teknisyen', 'tek', 'store', 'hizli')
AD = 'AyazBilisim' if STORE else 'AyazDestek' if MUSTERI or TEK else 'AyazTeknisyen'
M = pathlib.Path(__file__).resolve().parent
# 30.12.2026: eski 15116 kapisi kapatildi ki kendini kuran eski surumlere kimse baglanamasin
SUNUCU = '169.58.245.94:25116'
KEY = 'SOGdI0DiWpu0e7UvREwBD2m7esD8dYHKK0c7F1flzNM='

def d(yol, *ciftler):
    s = open(yol, encoding='utf-8', newline='').read()
    crlf = '\r\n' in s
    s = s.replace('\r\n', '\n')
    for a, b in ciftler:
        assert a in s, (yol, a)
        s = s.replace(a, b)
    open(yol, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)

sert = '("conn-type".to_owned(), "incoming".to_owned()), ("disable-installation".to_owned(), "Y".to_owned())' if MUSTERI else '("disable-installation".to_owned(), "Y".to_owned())' if TEK else ''
ekler = [
    ('RwLock::new("RustDesk".to_owned())', f'RwLock::new("{AD}".to_owned())'),
    ('&["rs-ny.rustdesk.com"]', f'&["{SUNUCU}"]'),
    ('OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=', KEY),
    ('self.get_string(key, "original", vec!["adaptive"])', 'self.get_string(key, "adaptive", vec!["original"])'),
]
if sert:
    ekler.append(('pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
                  f'pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(HashMap::from([{sert}]));'))
d('libs/hbb_common/src/config.rs', *ekler)
d('src/common.rs', ('    crate::get_custom_rendezvous_server(get_option("custom-rendezvous-server")).is_empty()\n', '    false\n'))
# Dogrudan baglanti bazi internetlerde takiliyor: uzaktan gelen baglanti hep kendi sunucumuzdan gecer (ayni agdaki PC'ler yine dogrudan).
if not HIZLI:
    d('src/rendezvous_mediator.rs', ('        let relay = local_proxy || ph.force_relay;\n', '        let relay = true;\n'))
else:
    # UDP ile delik acma kendi sunucumuzda varsayilan kapali; ac.
    d('src/common.rs', ("""        if v.is_empty() {
            if !is_public(&Config::get_rendezvous_server()) {
                return "N".to_owned();""", """        if v.is_empty() && key != keys::OPTION_ENABLE_UDP_PUNCH {
            if !is_public(&Config::get_rendezvous_server()) {
                return "N".to_owned();"""))
    # Dogrudan yol 4 sn icinde el sikisamazsa beklemeden sunucu uzerinden baglan.
    d('src/client.rs',
      ('        let (mut conn, kcp, mut typ, mut direct) = match direct_result {', '        let (mut conn, mut kcp, mut typ, mut direct) = match direct_result {'),
      ('        let res = Self::secure_connection(peer_id, signed_id_pk.clone(), key, &mut conn).await;\n        let pk: Option<Vec<u8>> = match res {',
       """        let res = if direct && !relay_server.is_empty() {
            match timeout(
                4000,
                Self::secure_connection(peer_id, signed_id_pk.clone(), key, &mut conn),
            )
            .await
            {
                Ok(r) => r,
                Err(_) => Err(anyhow!("direct handshake timeout")),
            }
        } else {
            Self::secure_connection(peer_id, signed_id_pk.clone(), key, &mut conn).await
        };
        let pk: Option<Vec<u8>> = match res {"""),
      ('            Err(e) if typ == "WebRTC" && !relay_server.is_empty() => {', '            Err(e) if (typ == "WebRTC" || direct) && !relay_server.is_empty() => {\n                kcp = None;'))
    # Dogrudan baglanti sonradan donarsa da sunucu uzerinden yeniden baglan.
    d('src/client/io_loop.rs', ("""                            if last_recv_time.elapsed() >= SEC30 {
                                self.handler.msgbox("error", "Connection Error", "Timeout", "");""", """                            if last_recv_time.elapsed() >= SEC30 {
                                let dogrudan = self.handler.lc.read().unwrap().direct == Some(true);
                                self.handler.msgbox(if dogrudan { "relay-hint2" } else { "error" }, "Connection Error", "Timeout", "");"""))
    d('flutter/lib/models/model.dart', ("      showRelayHintDialog(sessionId, type, title, text, dialogManager, peerId);\n", """      // Kullaniciya sormadan sunucu uzerinden yeniden baglan ve bu bilgisayar icin hatirla.
      bind.sessionPeerOption(
          sessionId: sessionId, name: 'force-always-relay', value: 'Y');
      reconnect(dialogManager, sessionId, true);
"""))
# Musteri surumu acilista yonetici izni ister; yoksa Windows bazi pencerelerde fareyi engeller.
d('src/core_main.rs', ('config::LocalConfig::get_option("pre-elevate-service") == "Y"', 'false' if STORE else 'true' if TEK else 'config::is_incoming_only()'))

W = 'flutter/windows/'
d(W + 'CMakeLists.txt', ('set(BINARY_NAME "rustdesk")', f'set(BINARY_NAME "{AD}")'))
ACIK = 'Ayaz Bilisim Uzaktan Destek'
d(W + 'runner/Runner.rc', ('"Purslane Tech Pte. Ltd." "\\0"', '"Ayaz Bilisim" "\\0"'), ('RustDesk Remote Desktop', ACIK),
  ('"InternalName", "rustdesk"', f'"InternalName", "{AD}"'), ('rustdesk.exe', AD + '.exe'), ('"RustDesk"', f'"{ACIK}"'))
for y in ('Cargo.toml', 'libs/portable/Cargo.toml'):
    d(y, ('ProductName = "RustDesk"', f'ProductName = "{ACIK}"'), ('FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{ACIK}"'),
      ('OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{AD}.exe"'))
d(W + 'runner/main.cpp', ('L"RustDesk"', f'L"{AD}"'))

for y in ('res/icon.ico', 'res/tray-icon.ico', W + 'runner/resources/app_icon.ico'):
    shutil.copy(M / 'icon.ico', y)
for y in ('res/icon.png', 'flutter/assets/icon.png'):
    shutil.copy(M / 'icon.png', y)
shutil.copy(M / 'icon.svg', 'flutter/assets/icon.svg')
for y in ('logo.png', 'logo_light.png', 'logo_dark.png'):
    shutil.copy(M / y, 'flutter/assets/' + y)

F = 'flutter/lib/'
d(F + 'common.dart', ('0xFF0071FF', '0xFF1F7A5C'), ('0x770071FF', '0x771F7A5C'), ('0xAA0071FF', '0xAA1F7A5C'), ('0xFF2C8CFF', '0xFF1F7A5C'))
d(F + 'desktop/widgets/tabbar_widget.dart', ('"RustDesk",', '"Ayaz Bilişim",'))
destek = """      buildTip(context),
      if (bind.isIncomingOnly())
        const SelectionArea(
          child: Text('Destek hattı: 0850 840 80 69',
              style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600)),
        ).marginOnly(top: 4, bottom: 8),
"""
if TEK:
    destek = destek.replace('      if (bind.isIncomingOnly())\n', '')
d(F + 'desktop/pages/desktop_home_page.dart',
  ("""      if (bind.isCustomClient())
        Align(
          alignment: Alignment.center,
          child: loadPowered(context),
        ),
""", ''), ('      buildTip(context),\n', destek),
  ('Color.fromARGB(255, 226, 66, 188)', 'Color(0xFF164A3C)'), ('Color.fromARGB(255, 244, 114, 124)', 'Color(0xFF1F7A5C)'))
if not MUSTERI:
    shutil.copy(M / 'ayaz_tanitim.dart', F + 'common/widgets/ayaz_tanitim.dart')
    d(F + 'desktop/pages/desktop_home_page.dart',
      ("import 'package:flutter_hbb/consts.dart';\n", "import 'package:flutter_hbb/common/widgets/ayaz_tanitim.dart';\nimport 'package:flutter_hbb/consts.dart';\n"),
      ('      child: ConnectionPage(),\n', '''      child: Column(
        children: [
          Expanded(child: ConnectionPage()),
          const Padding(
              padding: EdgeInsets.fromLTRB(12, 6, 12, 10),
              child: AyazTanitim()),
        ],
      ),
'''))
d(F + 'desktop/pages/install_page.dart', ('https://rustdesk.com/privacy.html', 'https://www.gnu.org/licenses/agpl-3.0.html'))
d(F + 'desktop/pages/desktop_setting_page.dart',
  ("""              InkWell(
                  onTap: () {
                    launchUrlString('https://rustdesk.com/privacy.html');
                  },
                  child: Text(
                    translate('Privacy Statement'),
                    style: linkStyle,
                  ).marginSymmetric(vertical: 4.0)),
""", """              SelectionArea(
                  child: const Text(
                          'Ayaz Bilişim Uzaktan Destek\\n0850 840 80 69 - destek@ayazhosting.com.tr')
                      .marginSymmetric(vertical: 4.0)),
"""), ("launchUrlString('https://rustdesk.com');", "launchUrlString('https://ayazhosting.com.tr');"),
  ('Color(0xFF2c8cff)', 'Color(0xFF164A3C)'),
  ('Purslane Tech Pte. Ltd.\\n$license', "Purslane Tech Pte. Ltd.\\nAGPL-3.0 lisanslı RustDesk 1.5.5 kaynak kodundan değiştirilerek üretilmiştir.\\n$license"))
# Turkce yazilarda kalan program adlari
s = open('src/lang/tr.rs', encoding='utf-8', newline='').read()
s, n = re.subn(r'(\("[^"\n]*",\s*")((?:[^"\\\n]|\\.)*)("\))', lambda m: m[1] + m[2].replace('RustDesk', 'Ayaz Bilişim') + m[3], s)
s = s.replace('Bağlanıyı kes', 'Bağlantıyı kes')
assert n > 500
open('src/lang/tr.rs', 'w', encoding='utf-8', newline='').write(s)
# Eski yeniden baglanma sayaci, elle yeniden baglaninca iptal edilmiyor ve canli baglantiyi kapatiyordu.
d('flutter/lib/models/model.dart',
  ("""    _cancelPendingMonitorRestore();
    bind.sessionReconnect(sessionId: sessionId, forceRelay: forceRelay);
""", """    _cancelPendingMonitorRestore();
    _timer?.cancel();
    _timer = null;
    bind.sessionReconnect(sessionId: sessionId, forceRelay: forceRelay);
"""))
# Ayni agdaki bilgisayarlar birbirinin adini/ID'sini gormesin: "Kesfedilen" sekmesi yok, ag aramasina cevap verilmez.
d('src/lan.rs', ('if p.cmd == "ping"\n', 'if false && p.cmd == "ping"\n'))
d('flutter/lib/models/peer_tab_model.dart', ('!isWeb && bind.mainGetLocalOption(key: "disable-discovery-panel") != "Y",', 'false,'))
# Pencere kapaninca program tamamen kapansin; arkada baglanti bekleyen hicbir sey kalmasin.
d('flutter/lib/common.dart',
  ("import 'dart:convert';\n", "import 'dart:convert';\nimport 'dart:io' show exit;\n"),
  ('      await windowManager.setPreventClose(false);\n      await windowManager.close();\n', """      await windowManager.setPreventClose(false);
      await windowManager.close();
      if (isWindows) {
        Future.delayed(const Duration(milliseconds: 800), () => exit(0));
      }
"""))
# Eski surumler kendini Windows servisi olarak kurabiliyordu (pencere kapaliyken de baglanti bekler). Yeni program acilinca onu kaldirir.
if TEK and not STORE:
    d('src/core_main.rs', ("""    #[cfg(windows)]
    {
        _is_quick_support |= """, """    #[cfg(windows)]
    if args.is_empty()
        && !_is_elevate
        && !_is_run_as_system
        && crate::platform::is_installed()
        && !crate::platform::windows::is_cur_exe_the_installed()
    {
        if let Err(e) = crate::platform::uninstall_me(false) {
            log::error!("eski kurulum kaldirilamadi: {}", e);
        }
    }
    // Eski surumden kalan "servis durduruldu" ayari yeni programi kapali baslatmasin.
    #[cfg(windows)]
    if args.is_empty() && !_is_elevate && !_is_run_as_system && !crate::platform::is_installed() {
        config::Config::set_option("stop-service".into(), "".into());
    }
    #[cfg(windows)]
    {
        _is_quick_support |= """))
print('TAMAM', AD)
