# SPDX-License-Identifier: Apache-2.0
#
# Called in scripts/test-readthedocs.sh via:
#
#  PYTHONDONTWRITEBYTECODE=1 "${VENV_PYTHON}" -m unittest discover \
#    -s tests -p 'test_*.py' -v
#
"""Protect the cumulative documentation history and its navigation hierarchy."""

from collections import Counter
from datetime import date
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest
import unicodedata
from urllib.parse import unquote, urlsplit

DOCS = Path(__file__).resolve().parents[1]
LANGS = ('en', 'fr', 'hr')
DATE = r'\d{4}-\d{2}-\d{2}'
LABEL = re.compile(rf'^\.\. _whats-new-({DATE})(?:-(\d{{2,}}))?:\n\n([^\n]+)\n([-~]+)\n', re.M)
LINK = re.compile(r':doc:`(?:[^`]*? <)?([^`<>]+)>?`')
COMMIT = re.compile(r'^\.\. Historical source commits: ([^\n]+)$', re.M)
BASELINE_PATH = DOCS / 'tests/whats_new_baseline.json'
BASELINE = json.loads(BASELINE_PATH.read_text(encoding='utf-8'))


def directory(lang):
    return DOCS if lang == 'en' else DOCS / lang


def read_history(text):
    """Parse the explicit date and topic headings, not localized prose."""
    result = {}
    current = None
    ids = set()
    headings = list(LABEL.finditer(text))
    for i, match in enumerate(headings):
        day, topic, title, underline = match.groups()
        date.fromisoformat(day)
        assert len(underline) >= len(title), f'Short heading underline: {title}'
        body = text[match.end():headings[i + 1].start() if i + 1 < len(headings) else len(text)]
        anchor = 'whats-new-' + day + ('-' + topic if topic else '')
        assert anchor not in ids, f'Duplicate anchor: {anchor}'
        ids.add(anchor)
        if not topic:
            assert day == title and set(underline) == {'-'}, f'Invalid date heading: {title}'
            current = day
            result[day] = {'commits': [], 'topics': {}}
            assert not re.search(r'^\* ', body, re.M), f'Unlabelled entry: {day}'
        else:
            assert current == day and set(underline) == {'~'}, f'Topic outside its date: {anchor}'
            bullets = re.findall(r'^\* .+', body, re.M)
            assert bullets, f'Empty topic: {anchor}'
            result[day]['topics'][anchor] = {'title': title, 'links': LINK.findall(body), 'entries': len(bullets)}
        result[day]['commits'].extend(COMMIT.findall(body))
    # Catch accidentally added dates/headings/entries that lack explicit labels.
    assert len(result) == len(re.findall(rf'^{DATE}\n-+\n', text, re.M)), 'Unlabelled date'
    assert sum(len(day['topics']) for day in result.values()) == len(re.findall(r'^[^\n]+\n~+\n', text, re.M)), 'Unlabelled topic'
    assert sum(t['entries'] for day in result.values() for t in day['topics'].values()) == len(re.findall(r'^\* ', text, re.M)), 'Unlabelled entry'
    assert result and list(result) == sorted(result, reverse=True), 'Dates not in reverse chronological order'
    assert all(day['topics'] for day in result.values()), 'Date has no topic'
    return result


def protect_baseline(history):
    for day, saved in BASELINE.items():
        assert day in history, f'Missing historical date: {day}'
        actual = history[day]
        assert not Counter(saved['commits']) - Counter(actual['commits']), f'Missing source commits: {day}'
        for anchor, topic in saved['topics'].items():
            assert anchor in actual['topics'], f'Missing historical topic: {anchor}'
            item = actual['topics'][anchor]
            assert item['entries'] >= topic['entries'], f'Missing historical entries: {anchor}'
            assert not Counter(topic['links']) - Counter(item['links']), f'Missing historical links: {anchor}'


def parity(history):
    return [(day, data['commits'], [(key, item['entries'], sorted(item['links']))
                                    for key, item in data['topics'].items()])
            for day, data in history.items()]


class Navigation(HTMLParser):
    """Collect the RTD toctree links, their nesting and page anchor targets."""
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.language = 'en'
        self.ids = set()
        self.items = []
        self.stack = []
        self.link = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.add(attrs['id'])
        if tag == 'html':
            self.language = attrs.get('lang', 'en').lower().split('-')[0]
        if tag == 'li':
            level = next((int(c.rsplit('l', 1)[1]) for c in attrs.get('class', '').split()
                          if re.fullmatch(r'toctree-l\d+', c)), None)
            self.stack.append({'level': level, 'title': None})
        if tag == 'a' and self.stack and self.stack[-1]['level'] is not None:
            self.link = [attrs.get('href', ''), '']

    def handle_data(self, data):
        if self.link is not None:
            self.link[1] += data

    def handle_endtag(self, tag):
        if tag == 'a' and self.link is not None:
            href, title = self.link
            title = ' '.join(title.split())
            self.stack[-1]['title'] = title
            self.items.append((self.stack[-1]['level'], title, href,
                               self.stack[-2]['title'] if len(self.stack) > 1 else None))
            self.link = None
        if tag == 'li' and self.stack:
            self.stack.pop()


def navigation_title(title):
    """Normalize harmless Docutils/Sphinx typography, not heading content."""
    title = unicodedata.normalize('NFC', title)
    return ' '.join(title.replace('\u2019', "'").replace('\u2018', "'").split())


def has_navigation_link(nav, level, title, parent=None):
    for depth, name, href, ancestor in nav.items:
        parts = urlsplit(href)
        if (depth == level and navigation_title(name) == navigation_title(title)
                and (parent is None or (ancestor is not None
                                        and navigation_title(parent) == navigation_title(ancestor)))
                and not parts.scheme and not parts.netloc
                and parts.path in ('', 'whats-new.html') and unquote(parts.fragment) in nav.ids):
            return True
    return False


def check_navigation(output):
    """Run against the real generated What's New page in every standard build."""
    path = output / 'whats-new.html'
    nav = Navigation(path.read_text(encoding='utf-8'))
    history = read_history((directory(nav.language) / 'whats-new.rst').read_text(encoding='utf-8'))
    for day, data in history.items():
        assert 'whats-new-' + day in nav.ids, f'{path}: missing stable date anchor {day}'
        assert has_navigation_link(nav, 2, day), f'{path}: missing date menu item {day}'
        for anchor, item in data['topics'].items():
            assert anchor in nav.ids, f'{path}: missing stable topic anchor {anchor}'
            assert has_navigation_link(nav, 3, item['title'], day), f'{path}: missing nested topic {day}: {item["title"]}'
    print(f'[PASS] What\'s New navigation: {len(history)} dates, '
          f'{sum(len(d["topics"]) for d in history.values())} topics: {path}')


def snapshot(history):
    return {day: {'commits': data['commits'], 'topics': {
        anchor: {'links': item['links'], 'entries': item['entries']}
        for anchor, item in data['topics'].items()}}
        for day, data in history.items()}


def update_baseline():
    histories = [read_history((directory(lang) / 'whats-new.rst').read_text(encoding='utf-8'))
                 for lang in LANGS]
    for history in histories:
        protect_baseline(history)
        assert parity(history) == parity(histories[0]), 'Translate new entries before updating baseline'
    BASELINE_PATH.write_text(json.dumps(snapshot(histories[0]), indent=2, ensure_ascii=True) + '\n',
                             encoding='utf-8')
    print(f'[PASS] Updated {BASELINE_PATH} without removing protected dates, topics, links or commits')


class WhatsNewTests(unittest.TestCase):
    def test_history_and_translation_parity(self):
        histories = []
        for lang in LANGS:
            with self.subTest(lang=lang):
                history = read_history((directory(lang) / 'whats-new.rst').read_text(encoding='utf-8'))
                protect_baseline(history)
                histories.append(history)
                for day in history.values():
                    for item in day['topics'].values():
                        for link in item['links']:
                            self.assertTrue((DOCS / (link + '.rst')).is_file(), link)
                            # conf.py deliberately shares the English Blinky walkthrough.
                            if link != 'walkthroughs/wolfboot-blinky':
                                self.assertTrue((directory(lang) / (link + '.rst')).is_file(), (lang, link))
                source = (directory(lang) / 'index.rst').read_text(encoding='utf-8')
                self.assertRegex(source, r'(?m)^\.\. toctree::\n   :maxdepth: [3-9]\n   :caption:[^\n]+\n\n   (?:[^\n]+<)?whats-new>?\n')
        for history in histories[1:]:
            self.assertEqual(parity(histories[0]), parity(history))
        self.assertEqual(snapshot(histories[0]), BASELINE,
                         'New entries must be recorded with test_whats_new.py --update-baseline')

    def test_truncation_and_link_removal_detected(self):
        text = (DOCS / 'whats-new.rst').read_text(encoding='utf-8')
        history = read_history(text)
        del history['2026-08-17']
        with self.assertRaisesRegex(AssertionError, 'Missing historical date'):
            protect_baseline(history)
        history = read_history(text)
        history['2026-12-04']['topics']['whats-new-2026-12-04-01']['links'].clear()
        with self.assertRaisesRegex(AssertionError, 'Missing historical links'):
            protect_baseline(history)
        history = read_history(text)
        history['2026-12-01']['commits'].clear()
        with self.assertRaisesRegex(AssertionError, 'Missing source commits'):
            protect_baseline(history)

    def test_navigation_parser(self):
        nav = Navigation('<html lang="fr"><ul><li class="toctree-l2"><a href="#date">2026-12-04</a>'
                         '<ul><li class="toctree-l3"><a href="#topic">Renode <em>simulation</em></a>'
                         '</li></ul></li></ul><section id="date"><section id="topic"></section></section></html>')
        self.assertEqual(nav.language, 'fr')
        self.assertEqual(nav.items[-1], (3, 'Renode simulation', '#topic', '2026-12-04'))
        self.assertEqual(nav.ids, {'date', 'topic'})

    def test_navigation_smart_apostrophe(self):
        title = "Cha\u00eenes d'outils multiplateformes"
        html = ('<html lang="fr"><ul><li class="toctree-l2"><a href="#date">2026-10-01</a>'
                '<ul><li class="toctree-l3"><a href="#topic">Cha\u00eenes d&#8217;outils multiplateformes</a>'
                '</li></ul></li></ul><section id="date"><section id="topic"></section></section></html>')
        nav = Navigation(html)
        self.assertTrue(has_navigation_link(nav, 3, title, '2026-10-01'))
        self.assertFalse(has_navigation_link(nav, 3, title, '2026-10-02'))
        self.assertFalse(has_navigation_link(nav, 2, title, '2026-10-01'))
        self.assertFalse(has_navigation_link(nav, 3, title + ' extra', '2026-10-01'))
        self.assertFalse(has_navigation_link(Navigation(html.replace('id="topic"', 'id="wrong"')),
                                             3, title, '2026-10-01'))
        self.assertFalse(has_navigation_link(Navigation(html.replace('href="#topic"',
                                             'href="https://example.com/#topic"')),
                                             3, title, '2026-10-01'))


if __name__ == '__main__':
    if sys.argv[1:] == ['--update-baseline']:
        update_baseline()
    else:
        unittest.main()
