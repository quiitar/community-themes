import 'dart:io';
import 'dart:typed_data';

import 'package:lxbox/models/theme_profile.dart';
import 'package:lxbox/services/theme_studio/portable_theme_codec.dart';

Uint8List testClip() {
  const count = 480;
  final wav = Uint8List(44 + count * 2);
  final data = ByteData.sublistView(wav);
  void tag(int start, String text) =>
      wav.setRange(start, start + 4, text.codeUnits);
  tag(0, 'RIFF');
  data.setUint32(4, wav.length - 8, Endian.little);
  tag(8, 'WAVE');
  tag(12, 'fmt ');
  data.setUint32(16, 16, Endian.little);
  data.setUint16(20, 1, Endian.little);
  data.setUint16(22, 1, Endian.little);
  data.setUint32(24, 24000, Endian.little);
  data.setUint32(28, 48000, Endian.little);
  data.setUint16(32, 2, Endian.little);
  data.setUint16(34, 16, Endian.little);
  tag(36, 'data');
  data.setUint32(40, count * 2, Endian.little);
  // Silent generated fixture PCM. No third-party sound or user media.
  return wav;
}

Future<void> main(List<String> args) async {
  if (args.first == 'verify') {
    for (final path in args.skip(1)) {
      final original = File(path).readAsBytesSync();
      final profile = await PortableThemeCodec.decode(original);
      print([
        'PASS',
        profile.wireSchemaVersion,
        profile.feedback.actions.length,
        profile.feedback.clips.length,
      ]);
    }
    return;
  }
  final v2 = await PortableThemeCodec.decode(
    File('test/fixtures/theme_studio/harbor-glass-studio-v2.monettheme')
        .readAsBytesSync(),
  );
  final clip = await PortableThemeCodec.decodeSound(testClip());
  final cue = ThemeFeedbackCue(
    sound: ThemeFeedbackSound.clip(clip.sha256, volumePermille: 350),
    haptic: ThemeFeedbackHaptic.pattern([
      ThemeFeedbackPulse(
        durationMs: 20,
        gapAfterMs: 15,
        amplitudePermille: 400,
      ),
      ThemeFeedbackPulse(
        durationMs: 20,
        gapAfterMs: 15,
        amplitudePermille: 400,
      ),
      ThemeFeedbackPulse(durationMs: 20, gapAfterMs: 0, amplitudePermille: 400),
    ]),
  );
  final profile = v2.copyWith(
    feedback: ThemeFeedback(
      defaults: cue,
      groups: {for (final group in ThemeFeedbackGroup.values) group: cue},
      actions: {for (final action in ThemeFeedbackAction.values) action: cue},
      clips: {clip.sha256: clip},
    ),
  );
  final bytes = await PortableThemeCodec.encode(profile);
  final roundTrip = await PortableThemeCodec.decode(bytes);
  if (roundTrip != profile || roundTrip.feedback.actions.length != 94) {
    throw StateError('exact v3 roundtrip failed');
  }
  File(args[1]).writeAsBytesSync(bytes);
  print([
    'Generated deterministic v3 fixture',
    bytes.length,
    roundTrip.feedback.actions.length,
    clip.sha256,
  ]);
}
