"""Strict app-interoperability and malicious-input vectors for feedback v3."""
import base64
import copy
import hashlib
import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest

from scripts import check_catalog as c
from test_catalog import encode, theme
from test_personalization_v2 import theme_v2

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/harbor-glass-studio-v3.monettheme'
FIXTURE_SHA = 'bbf0265b7c632f81d384f6f873e94a75183e98e8a3c2aa84e57d02b47dcd623e'


def theme_v3():
    return {**theme_v2(), 'schemaVersion': 3, 'feedback': {
        'defaults': {}, 'groups': {}, 'actions': {}, 'clips': {},
    }}


def wav(samples=480, sample=0):
    size = samples * 2
    return (struct.pack('<4sI4s4sIHHIIHH4sI', b'RIFF', 36 + size,
                        b'WAVE', b'fmt ', 16, 1, 1, 24000, 48000, 2, 16, b'data', size)
            + struct.pack('<h', sample) * samples)


def descriptor(payload):
    return {'mimeType': 'audio/wav', 'bytes': len(payload),
            'sha256': hashlib.sha256(payload).hexdigest(),
            'sampleCount': (len(payload) - 44) // 2,
            'data': base64.b64encode(payload).decode('ascii')}


def clip_theme(payload=None):
    value = theme_v3()
    clip = descriptor(wav() if payload is None else payload)
    value['feedback']['clips'][clip['sha256']] = clip
    value['feedback']['defaults']['sound'] = {
        'mode': 'clip', 'sha256': clip['sha256'], 'volumePermille': 350,
    }
    return value


def pulse(duration=20, gap=0, amplitude=400):
    return {'durationMs': duration, 'gapAfterMs': gap, 'amplitudePermille': amplitude}


class FeedbackTests(unittest.TestCase):
    def accept(self, value):
        self.assertEqual(c.validate_theme(encode(value)), value)

    def reject(self, value):
        with self.assertRaises(c.ValidationError):
            c.validate_theme(json.dumps(value).encode())

    def test_exact_app_fixture_full_registry_and_canonical_media(self):
        raw = FIXTURE.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), FIXTURE_SHA)
        self.assertEqual(c.validate_theme(raw), json.loads(raw))
        data = json.loads(raw)['feedback']
        self.assertEqual(len(data['actions']), 94)
        self.assertEqual(len(data['groups']), 7)
        self.assertEqual(len(data['clips']), 1)
        self.assertEqual(set(data['actions']), set(c.FEEDBACK_ACTIONS))
        self.assertEqual(set(data['groups']), set(c.FEEDBACK_GROUPS))

    def test_exact_version_envelopes(self):
        self.accept(theme_v3())
        for earlier in (theme(), theme_v2()):
            self.accept(earlier)
            self.reject({**earlier, 'feedback': theme_v3()['feedback']})
        for absent in ('personalization', 'feedback'):
            value = theme_v3()
            del value[absent]
            self.reject(value)
        for version in (0, 1, 2, 4, '3', 3.0, True, None):
            self.reject({**theme_v3(), 'schemaVersion': version})
        for value in (None, [], False, {'defaults': {}, 'groups': {}, 'actions': {}, 'clips': {}, 'enabled': True}):
            self.reject({**theme_v3(), 'feedback': value})

    def test_independent_axes_every_mode_and_bounds(self):
        value = clip_theme()
        digest = next(iter(value['feedback']['clips']))
        sounds = [{'mode': 'off'}, {'mode': 'system'}]
        for earcon in ('tick', 'pop', 'confirm', 'soft'):
            for volume in (0, 1000):
                sounds.append({'mode': 'builtIn', 'earcon': earcon, 'volumePermille': volume})
        sounds += [{'mode': 'clip', 'sha256': digest, 'volumePermille': volume} for volume in (0, 1000)]
        haptics = [{'mode': 'off'}, {'mode': 'system'}]
        haptics += [{'mode': 'preset', 'preset': p} for p in
                    ('selection', 'lightImpact', 'mediumImpact', 'heavyImpact')]
        haptics.append({'mode': 'pattern', 'pulses': {'p1': pulse(180, 0, 1000)}})
        for sound in [None, *sounds]:
            for haptic in [None, *haptics]:
                cue = {}
                if sound is not None:
                    cue['sound'] = sound
                if haptic is not None:
                    cue['haptic'] = haptic
                value['feedback']['defaults'] = cue
                self.accept(value)
                if cue:
                    value['feedback']['groups']['home'] = cue
                    value['feedback']['actions']['home.connect'] = cue
                    self.accept(value)

    def test_bad_modes_nulls_unknown_and_sparse_empty_overrides(self):
        for key in ('defaults', 'groups', 'actions', 'clips'):
            for invalid in (False, None, [], 0):
                value = theme_v3()
                value['feedback'][key] = invalid
                self.reject(value)
            value = theme_v3()
            del value['feedback'][key]
            self.reject(value)
        for cue in ({'sound': None}, {'haptic': None}, {'enabled': True}, {'trust': True},
                    {'sound': {'mode': 'system', 'volumePermille': 100}},
                    {'sound': {'mode': 'off', 'sha256': 'a' * 64}},
                    {'sound': {'mode': 'builtIn', 'earcon': 'tone', 'volumePermille': 100}},
                    {'sound': {'mode': 'builtIn', 'earcon': 'tick'}},
                    {'sound': {'mode': 'builtIn', 'earcon': 'tick', 'volumePermille': 1001}},
                    {'sound': {'mode': 'builtIn', 'earcon': 'tick', 'volumePermille': True}},
                    {'sound': {'mode': 'clip', 'sha256': 'https://x', 'volumePermille': 100}},
                    {'haptic': {'mode': 'system', 'preset': 'selection'}},
                    {'haptic': {'mode': 'off', 'pulses': {}}},
                    {'haptic': {'mode': 'preset', 'preset': 'alarm'}},
                    {'haptic': {'mode': 'preset', 'preset': None}}):
            value = theme_v3()
            value['feedback']['defaults'] = cue
            self.reject(value)
        for group, key, cue in (
            ('groups', 'home', {}), ('groups', 'unknown', {'sound': {'mode': 'off'}}),
            ('actions', 'home.connect', {}), ('actions', 'home.crashed', {'sound': {'mode': 'off'}}),
            ('actions', 'consent.accept', {'sound': {'mode': 'off'}}),
            ('actions', 'studio.playSound', {'sound': {'mode': 'off'}}),
            ('actions', 'home.Connect', {'sound': {'mode': 'off'}}),
        ):
            value = theme_v3()
            value['feedback'][group][key] = cue
            self.reject(value)

    def test_patterns_strict_contiguous_index_timing_and_bounds(self):
        good = {'p1': pulse(1, 1, 1), 'p2': pulse(1, 1, 400), 'p3': pulse(176, 0, 1000)}
        value = theme_v3()
        value['feedback']['defaults']['haptic'] = {'mode': 'pattern', 'pulses': good}
        self.accept(value)
        for pattern in ({}, [], None, {'p2': pulse()},
                        {'p1': pulse(20, 5), 'p3': pulse()},
                        {'p1': pulse(10, 5), 'p2': pulse(10, 5), 'p3': pulse(10, 5), 'p4': pulse()},
                        {'p1': pulse(181)}, {'p1': pulse(0)}, {'p1': pulse(True)},
                        {'p1': pulse(20, 1)}, {'p1': pulse(20, 0, 0)},
                        {'p1': pulse(20, 0, 1001)}, {'p1': pulse(20, 0, True)},
                        {'p1': pulse(100, 1), 'p2': pulse(80)},
                        {'p1': pulse(20, 0), 'p2': pulse(20)},
                        {'p1': {**pulse(), 'repeat': True}}):
            value['feedback']['defaults']['haptic']['pulses'] = pattern
            self.reject(value)

    def test_clip_wav_strict_header_descriptor_digest_padding(self):
        for n in (480, 481, 12000):
            self.accept(clip_theme(wav(n)))
        for n in (479, 12001):
            self.reject(clip_theme(wav(n)))
        original = wav()
        # Even with a valid recomputed hash and size, each bad header is rejected.
        for offset in (0, 4, 8, 12, 16, 20, 22, 24, 28, 32, 34, 36, 40):
            malformed = bytearray(original)
            malformed[offset] ^= 1
            self.reject(clip_theme(bytes(malformed)))
        self.reject(clip_theme(original + b'JUNK' + b'\0' * 4))
        for delta in ({'mimeType': 'audio/mpeg'}, {'bytes': 1005}, {'sampleCount': 481},
                      {'sampleCount': True}, {'sha256': '0' * 64}, {'filename': 'private.wav'},
                      {'data': 'A' * 1340}, {'data': descriptor(original)['data'][:-2] + 'B='}):
            value = clip_theme()
            digest = next(iter(value['feedback']['clips']))
            value['feedback']['clips'][digest].update(delta)
            self.reject(value)
        # Key and descriptor must both match the actual media (even orphaned).
        orphan = theme_v3()
        orphan['feedback']['clips']['a' * 64] = descriptor(original)
        self.reject(orphan)
        orphan['feedback']['clips']['a' * 64]['sha256'] = 'a' * 64
        self.reject(orphan)
        value = theme_v3()
        digest = 'a' * 64
        for scope in ('defaults', 'groups', 'actions'):
            value = theme_v3()
            cue = {'sound': {'mode': 'clip', 'sha256': digest, 'volumePermille': 100}}
            if scope == 'defaults':
                value['feedback'][scope] = cue
            else:
                value['feedback'][scope]['home' if scope == 'groups' else 'home.connect'] = cue
            self.reject(value)

    def test_clip_caps_exact_count_exact_aggregate_and_one_sample_over(self):
        value = theme_v3()
        clips = [descriptor(wav(sample=n)) for n in range(25)]
        value['feedback']['clips'] = {x['sha256']: x for x in clips[:24]}
        self.accept(value)
        value['feedback']['clips'][clips[24]['sha256']] = clips[24]
        self.reject(value)
        large = [descriptor(wav(12000, n)) for n in range(21)]
        remaining = (512 * 1024 - sum(x['bytes'] for x in large) - 44) // 2
        for count, valid in ((remaining, True), (remaining + 1, False)):
            descriptors = [*large, descriptor(wav(count, 100))]
            value['feedback']['clips'] = {x['sha256']: x for x in descriptors}
            (self.accept if valid else self.reject)(value)

    def test_versioned_lexical_size_and_structural_budgets(self):
        for version, obj, limit in ((1, theme(), 1600000), (2, theme_v2(), 1600000),
                                    (3, theme_v3(), 4 * 1024 * 1024)):
            raw = encode(obj)
            padded = raw + b' ' * (limit - len(raw))
            self.assertEqual(c.validate_theme(padded), obj)
            with self.assertRaises(c.ValidationError):
                c.validate_theme(padded + b' ')
            for invalid in (b'\xef\xbb\xbf' + raw, raw.replace(
                f'"schemaVersion": {version}'.encode(), f'"schemaVersion": {version}.0'.encode()),
                raw.replace(b'"name":', b'"na\\u006de": "A", "name":'),
                b'{}{}', b'{"a":"\\ud800"}', b'{"a":[]}'):
                with self.assertRaises(c.ValidationError):
                    c.parse_theme_json(invalid)
        for version, keys, values in ((1, 64, 512), (2, 64, 512), (3, 128, 4096)):
            valid = {'schemaVersion': version, 'x': {str(i): 1 for i in range(keys)}}
            self.assertEqual(c.parse_theme_json(encode(valid)), valid)
            valid['x']['tooMany'] = 1
            with self.assertRaises(c.ValidationError):
                c.parse_theme_json(encode(valid))
            # Root value count: schemaVersion + x + N child objects + fields.
            payload = {'schemaVersion': version, 'x': {}}
            remaining = values - 2
            group = 0
            while remaining:
                n = min(keys, remaining - 1)
                payload['x'][str(group)] = {str(i): 0 for i in range(n)}
                remaining -= n + 1
                group += 1
            self.assertEqual(c.parse_theme_json(encode(payload)), payload)
            payload['excess'] = 1
            with self.assertRaises(c.ValidationError):
                c.parse_theme_json(encode(payload))
            valid = {'schemaVersion': version, 'x': {'a': {'b': {'c': {'d': {'e': {'f': {'g': 1}}}}}}}}
            self.assertEqual(c.parse_theme_json(encode(valid)), valid)
            valid['x']['a']['b']['c']['d']['e']['f']['g'] = {'h': {'i': 1}}
            with self.assertRaises(c.ValidationError):
                c.parse_theme_json(encode(valid))

    def test_v3_catalog_mixed_exact_version_and_downgrade(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for slug, payload in [('alpha', encode(theme())), ('beta', encode(theme_v2())),
                                  ('gamma', FIXTURE.read_bytes())]:
                target = root / 'themes' / slug
                shutil.copytree(ROOT / 'themes/harbor-glass', target)
                (target / 'theme.monettheme').write_bytes(payload)
                if slug == 'beta':
                    previous_mixed = c.generate_catalog(root)
            index = c.generate_catalog(root)
            self.assertEqual(index, c.generate_catalog(root))
            data = json.loads(index)
            self.assertEqual(data['schemaVersion'], 3)
            self.assertEqual([x['themeSchemaVersion'] for x in data['themes']], [1, 2, 3])
            self.assertTrue(all(x['license'] == 'AGPL-3.0-only' for x in data['themes']))
            for entry in data['themes']:
                desc = entry['package']
                actual = (root / desc['path']).read_bytes()
                self.assertEqual(desc['sha256'], hashlib.sha256(actual).hexdigest())
                self.assertEqual(desc['bytes'], len(actual))
            (root / 'catalog.json').write_bytes(index)
            c.check_catalog(root)
            metadata = root / 'themes/gamma/metadata.json'
            original_metadata = metadata.read_bytes()
            for invalid_license in ('MIT', 'GPL-3.0-only', ''):
                metadata.write_bytes(encode({'author': 'Example', 'license': invalid_license}))
                with self.assertRaises(c.ValidationError):
                    c.generate_catalog(root)
            metadata.write_bytes(original_metadata)
            self.assertEqual(c.generate_catalog(root), index)
            for version in (1, 2, 4):
                bad = {**data, 'schemaVersion': version}
                (root / 'catalog.json').write_bytes(c.canonical_json(bad))
                with self.assertRaises(c.ValidationError):
                    c.check_catalog(root)
            shutil.rmtree(root / 'themes/gamma')
            self.assertEqual(c.generate_catalog(root), previous_mixed)

    def test_v3_schema_additive_and_registry_exact(self):
        v2 = json.loads((ROOT / 'schemas/monettheme-v2.schema.json').read_bytes())
        v3 = json.loads((ROOT / 'schemas/monettheme-v3.schema.json').read_bytes())
        self.assertEqual(v3['properties']['schemaVersion'], {'const': 3})
        self.assertEqual(set(v3['required']), set(v2['required']) | {'feedback'})
        for key, value in v2['$defs'].items():
            self.assertEqual(v3['$defs'][key], value)
        feedback = v3['$defs']['feedback']['properties']
        self.assertEqual(set(feedback['actions']['properties']), set(c.FEEDBACK_ACTIONS))
        self.assertEqual(set(feedback['groups']['properties']), set(c.FEEDBACK_GROUPS))
        cat3 = json.loads((ROOT / 'schemas/catalog-v3.schema.json').read_bytes())
        self.assertEqual(cat3['properties']['schemaVersion'], {'const': 3})
        self.assertEqual(cat3['properties']['themes']['items']['properties']['license'], {'const': 'AGPL-3.0-only'})
        self.assertEqual(cat3['properties']['themes']['contains']['properties']['themeSchemaVersion'], {'const': 3})
