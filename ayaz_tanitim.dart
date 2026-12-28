import 'dart:io';

import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';

/// Ayaz Bilisim tanitim alani: hizmetler, telefon ve site.
class AyazTanitim extends StatelessWidget {
  const AyazTanitim({Key? key}) : super(key: key);

  static const Map<String, IconData> _hizmetler = {
    'Web Hosting': Icons.language,
    'VPS / VDS': Icons.dns,
    'Alan Adı': Icons.alternate_email,
    'Sanal Santral': Icons.headset_mic,
    'Güvenlik Kamerası': Icons.videocam,
    'Bilgisayar Tamiri': Icons.build,
    'Web Sitesi': Icons.web,
    'Özel Program': Icons.code,
  };

  void _site() {
    launchUrl(Uri.parse('https://ayazhosting.com.tr/'),
        mode: LaunchMode.externalApplication);
  }

  void _ara() {
    if (Platform.isAndroid) {
      launchUrl(Uri.parse('tel:+908508408069'));
    } else {
      _site();
    }
  }

  Widget _hizmet(String ad, IconData simge) {
    return InkWell(
      onTap: _site,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 5),
        decoration: BoxDecoration(
          color: const Color(0x26FFFFFF),
          borderRadius: BorderRadius.circular(4),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(simge, size: 14, color: const Color(0xFFFFB48A)),
            const SizedBox(width: 6),
            Text(ad, style: const TextStyle(fontSize: 12, color: Colors.white)),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Material(
      color: const Color(0xFF164A3C),
      borderRadius: BorderRadius.circular(8),
      child: Container(
        width: double.infinity,
        padding: const EdgeInsets.fromLTRB(14, 10, 14, 12),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          children: [
            Wrap(
              spacing: 16,
              runSpacing: 4,
              crossAxisAlignment: WrapCrossAlignment.center,
              children: [
                const Text('Ayaz Bilişim',
                    style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.w700,
                        color: Colors.white)),
                InkWell(
                  onTap: _ara,
                  child: const Text('0850 840 80 69',
                      style: TextStyle(
                          fontSize: 15,
                          fontWeight: FontWeight.w700,
                          color: Color(0xFFFFB48A))),
                ),
                InkWell(
                  onTap: _site,
                  child: const Text('ayazhosting.com.tr',
                      style: TextStyle(
                          fontSize: 13,
                          color: Colors.white,
                          decoration: TextDecoration.underline,
                          decorationColor: Colors.white)),
                ),
              ],
            ),
            const SizedBox(height: 9),
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: [
                for (final h in _hizmetler.entries) _hizmet(h.key, h.value),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
