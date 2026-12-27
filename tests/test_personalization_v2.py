"""Independent contract vectors for the Studio v2 wire and index extension."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock

from scripts import check_catalog as c
from test_catalog import encode, media, png, theme

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests/fixtures/harbor-glass-studio-v2.monettheme'
V1_CATALOG_SHA = '58385ff0cf3cd2a14ce42f92f73bdb8e9bcfa06c5c4d3e2da18fd47e844f491e'
V1_THEME_SHA = '1e97baadd4c81f24f1a25e00a614afaa7293eae2639773721e5bde9b56d343a5'
V2_FIXTURE_SHA = 'abbc9202745a3b44e13c1a7bbaa0ef37bb4b4f96b262c50fb73e462fe61db5bd'

# Review these independently against theme_personalization.dart / FORMAT-v2.
LABELS = {'nav.home': 20, 'nav.servers': 20, 'nav.settings': 20,
          'servers.tabNodes': 32, 'servers.tabSources': 32,
          'settings.appearance': 32, 'settings.studio': 32,
          'home.connectAlias': 32, 'home.disconnectAlias': 32,
          'source.addAlias': 32, 'source.refreshAlias': 32}
STANDARD = {'shapeFamily': ('rounded', 'soft', 'expressive'),
            'cornerRadiusDp': (16, 32), 'paddingDp': (8, 24), 'gapDp': (2, 16)}
COMPONENTS = {key: STANDARD for key in ('card', 'routeCard', 'sourceCard', 'sheet',
                                       'dockSurface', 'titlePill', 'snack')}
COMPONENTS.update(nodeRow={**STANDARD, 'minRowHeightDp': (48, 72)},
                  island={**STANDARD, 'seamDp': (4, 12), 'minRowHeightDp': (48, 72)},
                  dockIndicator={'cornerRadiusDp': (12, 16)},
                  hero={'idleShape': ('cookie', 'squircle', 'rounded'),
                        'connectedShape': ('cookie', 'squircle', 'rounded'),
                        'cookieLobes': (6, 10), 'cookieAmplitudePermille': (30, 60),
                        'gapDp': (2, 16)})
MOTIONS = ('press', 'nav', 'hero', 'sheets', 'expand', 'reorder', 'refresh')


def theme_v2():
    sample = theme()
    sample.update(schemaVersion=2, personalization={'labels': {}, 'components': {}, 'motion': {}})
    return sample


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


class PersonalizationTests(unittest.TestCase):
    def accept(self, obj):
        self.assertEqual(c.validate_theme(encode(obj)), obj)

    def reject(self, obj):
        with self.assertRaises(c.ValidationError):
            c.validate_theme(json.dumps(obj).encode())

    def override(self, group, key, value):
        obj = theme_v2()
        obj['personalization'][group][key] = value
        return obj

    def test_unicode_version_must_match_local_portable_codec(self):
        # Do not silently accept new unassigned code points on a future UCD.
        with mock.patch.object(c.unicodedata, 'unidata_version', '16.0.0'):
            self.reject(theme_v2())
            self.accept(theme())  # preserve the published v1 checker contract

    def test_exact_application_fixture_accepted_including_media(self):
        raw = FIXTURE.read_bytes()
        self.assertEqual(digest(raw), V2_FIXTURE_SHA)
        decoded = c.validate_theme(raw)
        self.assertEqual(decoded, json.loads(raw))
        self.assertEqual(decoded['schemaVersion'], 2)
        self.assertEqual(set(decoded['personalization']['labels']['nav.home']), {'en', 'ru', 'zh'})
        self.assertIn('background', decoded['variants']['light'])
        self.assertIn('background', decoded['variants']['dark'])

    def test_envelope_and_empty_groups_no_downgrade(self):
        self.accept(theme_v2())
        obj = theme_v2()
        del obj['personalization']
        self.reject(obj)
        for version in (1, 0, 3, True, 2.0, '2', None):
            obj = theme_v2()
            obj['schemaVersion'] = version
            self.reject(obj)
        for key in ('labels', 'components', 'motion'):
            obj = theme_v2()
            del obj['personalization'][key]
            self.reject(obj)
            for invalid in ([], 1, None, False):
                obj = theme_v2()
                obj['personalization'][key] = invalid
                self.reject(obj)
        obj = theme_v2()
        obj['personalization']['extra'] = {}
        self.reject(obj)
        obj = theme_v2()
        obj['personalization'] = None
        self.reject(obj)

    def test_label_ids_locales_scalar_limits_and_safe_text(self):
        for key, limit in LABELS.items():
            with self.subTest(key=key):
                self.accept(self.override('labels', key, {'en': 'a', 'ru': 'Я' * limit,
                                                          'zh': '潮' * limit}))
                self.accept(self.override('labels', key, {'en': '🌊' * limit}))
                for invalid in ('🌊' * (limit + 1), '', ' a', 'a ', 'e\u0301',
                                'a\u202eb', 'a\u200db', 'a\u2028b', 'a\x7fb',
                                '\ud800', '\ue000', '\u0378', 'HTTP://x', 'WWW.X',
                                '/tmp', 'a\\b', '<x>', 'a@b', True, 2, None):
                    self.reject(self.override('labels', key, {'ru': invalid}))
        self.accept(self.override('labels', 'nav.home', {'zh': '我的首页'}))
        for invalid in ({}, {'EN': 'A'}, {'zh-CN': '潮'}, {'ru': 'Я', 'de': 'D'},
                        {'locale': 'en'}, None, 'A', []):
            self.reject(self.override('labels', 'nav.home', invalid))
        for unknown in ('status.connected', 'home.cancel', 'security.consent', 'identity.hwid',
                        'source.name', 'nav.Home', 'home.disconnect', 'vpn', 'url'):
            self.reject(self.override('labels', unknown, {'en': 'A'}))

    def test_every_component_field_and_boundary_no_cross_component_override(self):
        all_fields = set().union(*(fields for fields in COMPONENTS.values()))
        for key, fields in COMPONENTS.items():
            for field, bounds in fields.items():
                with self.subTest(key=key, field=field):
                    for value in bounds:
                        self.accept(self.override('components', key, {field: value}))
                    invalid = [None, True, False, [], {}]
                    if type(bounds[0]) is int:
                        invalid.extend((bounds[0] - 1, bounds[-1] + 1, float(bounds[0]), str(bounds[0])))
                    else:
                        invalid.extend(('arbitrary', 'COOKIE', 1))
                    for value in invalid:
                        self.reject(self.override('components', key, {field: value}))
            for forbidden in all_fields - fields.keys():
                value = next(d[forbidden][0] for d in COMPONENTS.values() if forbidden in d)
                self.reject(self.override('components', key, {forbidden: value}))
            for invalid in ({}, {'path': 'M0 0'}, None, []):
                self.reject(self.override('components', key, invalid))
        self.reject(self.override('components', 'script', {'cornerRadiusDp': 28}))

    def test_exact_motion_groups_fields_and_ranges(self):
        for group in MOTIONS:
            with self.subTest(group=group):
                for enabled in (False, True):
                    for value in (750, 1250):
                        for intensity in (0, 1000):
                            self.accept(self.override('motion', group, {'enabled': enabled,
                                'durationPermille': value, 'intensityPermille': intensity}))
                for style in ('spring', 'settle'):
                    obj = self.override('motion', group, {'spatialStyle': style})
                    (self.reject if group == 'refresh' else self.accept)(obj)
                for value in ({}, {'enabled': 0}, {'enabled': 1}, {'enabled': 'true'},
                              {'enabled': None}, {'durationPermille': True},
                              {'durationPermille': 749}, {'durationPermille': 1251},
                              {'intensityPermille': False}, {'intensityPermille': -1},
                              {'intensityPermille': 1001}, {'intensityPermille': 1.0},
                              {'spatialStyle': 'curve'}, {'delay': 1}, {'loop': True}, None, []):
                    self.reject(self.override('motion', group, value))
        self.reject(self.override('motion', 'network', {'enabled': True}))

    def test_v2_inherits_portable_lexical_and_media_boundaries(self):
        obj = self.override('labels', 'nav.home', {'en': 'A'})
        raw = encode(obj)
        self.accept(obj)
        for bad in (raw.replace(b'"en": "A"', b'"en": "A", "e\\u006e": "B"'),
                    raw.replace(b'"schemaVersion": 2', b'"schemaVersion": 2.0'),
                    raw.replace(b'"schemaVersion": 2', b'"schemaVersion": 2e0'),
                    b'\xef\xbb\xbf' + raw):
            self.assertNotEqual(bad, raw)
            with self.assertRaises(c.ValidationError):
                c.validate_theme(bad)
        for mode, value in [('dark', {'source': 'device', 'seed': '#86D4DE',
                                        'roles': {'primary': '#000000', 'onPrimary': '#FFFFFF'}}),
                            ('amoled', {'source': 'seed', 'seed': '#FFFFFF', 'background': media(png())}),
                            ('light', {'source': 'seed', 'seed': '#000000',
                                       'roles': {'primary': '#000000'}})]:
            sample = theme_v2()
            sample['variants'][mode] = value
            self.reject(sample)
        sample = theme_v2()
        sample['variants']['dark']['background'] = media(png())
        self.accept(sample)
        sample['variants']['dark']['background']['sha256'] = '0' * 64
        self.reject(sample)


class CatalogVersionTests(unittest.TestCase):
    def test_published_v1_catalog_and_demo_bytes_preserved(self):
        expected = (ROOT / 'catalog.json').read_bytes()
        self.assertEqual(digest(expected), V1_CATALOG_SHA)
        self.assertEqual(digest((ROOT / 'themes/harbor-glass/theme.monettheme').read_bytes()), V1_THEME_SHA)
        self.assertEqual(c.generate_catalog(ROOT), expected)
        c.check_catalog(ROOT)

    def test_mixed_and_v2_only_indexes_match_pinned_reader_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            v1 = root / 'themes' / 'alpha'
            v2 = root / 'themes' / 'zulu'
            shutil.copytree(ROOT / 'themes/harbor-glass', v1)
            shutil.copytree(v1, v2)
            (v2 / 'theme.monettheme').write_bytes(FIXTURE.read_bytes())
            raw = c.generate_catalog(root)
            self.assertEqual(raw, c.generate_catalog(root))
            doc = json.loads(raw)
            self.assertEqual(doc['schemaVersion'], 2)
            self.assertEqual(doc['status'], 'preview')
            self.assertTrue(all(entry['license'] == 'AGPL-3.0-only' for entry in doc['themes']))
            self.assertEqual([(v['id'], v['themeSchemaVersion']) for v in doc['themes']],
                             [('alpha', 1), ('zulu', 2)])
            for entry in doc['themes']:
                for descriptor in ('package', 'preview'):
                    path = root / entry[descriptor]['path']
                    self.assertEqual(entry[descriptor]['bytes'], path.stat().st_size)
                    self.assertEqual(entry[descriptor]['sha256'], digest(path.read_bytes()))
            index = root / 'catalog.json'
            index.write_bytes(raw)
            c.check_catalog(root)
            for variant in ('wrong_version', 'missing_version', 'root_v1', 'bool', 'hash', 'extra'):
                tampered = copy.deepcopy(doc)
                if variant == 'wrong_version':
                    tampered['themes'][1]['themeSchemaVersion'] = 1
                elif variant == 'missing_version':
                    tampered['themes'][0].pop('themeSchemaVersion')
                elif variant == 'root_v1':
                    tampered['schemaVersion'] = 1
                elif variant == 'bool':
                    tampered['themes'][0]['themeSchemaVersion'] = True
                elif variant == 'hash':
                    tampered['themes'][1]['package']['sha256'] = '0' * 64
                else:
                    tampered['themes'][0]['url'] = 'https://example.test'
                index.write_bytes(c.canonical_json(tampered))
                with self.assertRaises(c.ValidationError):
                    c.check_catalog(root)
            shutil.rmtree(v1)
            only = json.loads(c.generate_catalog(root))
            self.assertEqual(only['schemaVersion'], 2)
            self.assertEqual(only['themes'][0]['themeSchemaVersion'], 2)
            (v2 / 'theme.monettheme').write_bytes(encode(theme()))
            legacy = json.loads(c.generate_catalog(root))
            self.assertEqual(legacy['schemaVersion'], 1)
            self.assertNotIn('themeSchemaVersion', legacy['themes'][0])


class SchemaMirrorTests(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT / 'schemas' / (name + '.schema.json')).read_bytes())

    def test_v2_manifest_schema_preserves_v1_structure_and_local_refs(self):
        v1 = self.load('monettheme-v1')
        v2 = self.load('monettheme-v2')
        self.assertEqual(v2['properties']['schemaVersion'], {'const': 2})
        self.assertEqual(set(v2['required']), set(v1['required']) | {'personalization'})
        self.assertEqual({k: v for k, v in v2['properties'].items() if k not in ('schemaVersion', 'personalization')},
                         {k: v for k, v in v1['properties'].items() if k != 'schemaVersion'})
        for key, value in v1['$defs'].items():
            self.assertEqual(v2['$defs'][key], value)
        def visit(value):
            if isinstance(value, dict):
                if '$ref' in value:
                    self.assertTrue(value['$ref'].startswith('#/$defs/'))
                    self.assertIn(value['$ref'].split('/')[-1], v2['$defs'])
                for item in value.values():
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
        visit(v2)

    def test_every_sparse_schema_rule_matches_independent_contract(self):
        schema = self.load('monettheme-v2')
        defs = schema['$defs']
        groups = defs['personalization']
        self.assertEqual(set(groups['required']), {'labels', 'components', 'motion'})
        self.assertFalse(groups['additionalProperties'])
        def deref(ref):
            return defs[ref['$ref'].split('/')[-1]]
        label_defs = groups['properties']['labels']['properties']
        self.assertEqual(set(label_defs), LABELS.keys())
        for name, maximum in LABELS.items():
            schema = deref(label_defs[name])
            self.assertFalse(schema['additionalProperties'])
            self.assertEqual(schema['minProperties'], 1)
            self.assertEqual(schema['properties'], {
                loc: {'type': 'string', 'minLength': 1, 'maxLength': maximum}
                for loc in ('en', 'ru', 'zh')})
        components = groups['properties']['components']['properties']
        self.assertEqual(set(components), COMPONENTS.keys())
        for name, fields in COMPONENTS.items():
            schema = deref(components[name])
            self.assertFalse(schema['additionalProperties'])
            self.assertEqual(schema['minProperties'], 1)
            expected = {}
            for field, bounds in fields.items():
                if type(bounds[0]) is int:
                    expected[field] = {'type': 'integer', 'minimum': bounds[0], 'maximum': bounds[1]}
                else:
                    expected[field] = {'type': 'string', 'enum': list(bounds)}
            self.assertEqual(schema['properties'], expected)
        motion = groups['properties']['motion']['properties']
        self.assertEqual(set(motion), set(MOTIONS))
        for group in MOTIONS:
            schema = deref(motion[group])
            self.assertFalse(schema['additionalProperties'])
            self.assertEqual(schema['minProperties'], 1)
            expected = {'enabled': {'type': 'boolean'},
                        'durationPermille': {'type': 'integer', 'minimum': 750, 'maximum': 1250},
                        'intensityPermille': {'type': 'integer', 'minimum': 0, 'maximum': 1000}}
            if group != 'refresh':
                expected['spatialStyle'] = {'type': 'string', 'enum': ['spring', 'settle']}
            self.assertEqual(schema['properties'], expected)

    def test_catalog_v2_schema_requires_entries_declared_and_one_v2(self):
        v1 = self.load('catalog-v1')
        v2 = self.load('catalog-v2')
        self.assertEqual(v2['properties']['schemaVersion'], {'const': 2})
        item = v2['properties']['themes']['items']
        self.assertEqual(item['properties']['themeSchemaVersion'], {'type': 'integer', 'enum': [1, 2]})
        self.assertEqual(set(item['required']), set(v1['properties']['themes']['items']['required']) | {'themeSchemaVersion'})
        self.assertEqual(v2['properties']['themes']['contains'], {
            'properties': {'themeSchemaVersion': {'const': 2}}, 'required': ['themeSchemaVersion']})
