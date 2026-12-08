"""Feature tests for the features in notes/keep.md.

Expected values are what the legacy site (Wagtail 2.16 / Django 4.0) actually
returned on 2026-12-08. Do not change them during the upgrade: change the code.

Run:  python manage.py test bakerydemo.tests --settings=bakerydemo.settings.test --keepdb

Only HTTP responses and the stdlib are used (no wagtail imports), so the same
file runs unchanged before and after the upgrade.
Not covered here: the ☰ button really opening the menu (needs a browser click).
"""
import html
import json
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.test import TestCase

POSTS = {  # blog index, newest first
    '/blog/icelandic-baking/': 'The Great Icelandic Baking Show',
    '/blog/desserts-benefits/': 'Desserts with Benefits',
    '/blog/bread-circuses/': 'Bread and Circuses',
    '/blog/joy-baking-soda/': 'The Joy of (Baking) Soda',
    '/blog/sliced-bread/': 'The Greatest Thing Since Sliced Bread',
    '/blog/wild-yeast/': 'Tracking Wild Yeast',
}
LOCATIONS = ['new-york', 'reykjavik', 'london', 'wellington', 'hofn', 'akranes']
DETAIL_LINK = re.compile(r'href="(/(?:blog|breads|locations)/(?!tags/)[\w-]+/)"')


def text(response):
    """Visible text of a page, whitespace collapsed."""
    body = response.content.decode()
    body = re.sub(r'<(script|style)\b.*?</\1>', ' ', body, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', body)))


def detail_links(response):
    return set(DETAIL_LINK.findall(response.content.decode()))


class MenuTests(TestCase):
    def test_top_menu_order_and_targets(self):
        page = self.client.get('/').content.decode()
        nav = page[page.index('id="main-navigation"'):]
        nav = nav[:nav.index('</nav>')]
        links = re.findall(r'<a href="([^"]+)"[^>]*>\s*([^<]+?)\s*<', nav)
        self.assertEqual(links, [
            ('/breads/', 'Breads'), ('/locations/', 'Locations'), ('/blog/', 'Blog'),
            ('/gallery/', 'Gallery'), ('/contact-us/', 'Contact Us'), ('/about/', 'About'),
        ])
        for url, _ in links:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_logo_search_box_and_menu_button_on_every_page(self):
        for url in ['/', '/breads/', '/locations/reykjavik/', '/blog/wild-yeast/', '/contact-us/', '/about/']:
            page = self.client.get(url).content.decode()
            self.assertIn('href="/"', page, url)
            self.assertRegex(page, r'<input[^>]*name="q"', url)
            self.assertRegex(page, r'<button[^>]*main-navigation', url)  # ☰ targets the menu


class BlogTests(TestCase):
    def test_index_lists_posts_newest_first(self):
        t = text(self.client.get('/blog/'))
        positions = [t.index(title) for title in POSTS.values()]
        self.assertEqual(positions, sorted(positions))

    def test_index_shows_all_tags(self):
        tags = set(re.findall(r'href="/blog/tags/([\w-]+)/?"', self.client.get('/blog/').content.decode()))
        self.assertEqual(tags, {'baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast'})

    def test_tag_keeps_only_its_posts(self):
        cases = {
            'yeast': {'/blog/wild-yeast/', '/blog/bread-circuses/', '/blog/joy-baking-soda/'},
            'soda': {'/blog/joy-baking-soda/'},
        }
        for tag, posts in cases.items():
            r = self.client.get(f'/blog/tags/{tag}/')
            self.assertEqual(r.status_code, 200)
            self.assertEqual(detail_links(r) & set(POSTS), posts, tag)

    def test_unknown_tag_goes_back_to_index(self):
        r = self.client.get('/blog/tags/nope/')
        self.assertEqual((r.status_code, r['Location']), (302, '/blog/'))

    def test_post_detail(self):
        for url, title in POSTS.items():
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertIn(title, text(r))


class BreadTests(TestCase):
    def test_list_shows_origin_and_type_per_bread(self):
        t = text(self.client.get('/breads/'))
        self.assertEqual(t.count(' Origin '), 11)
        self.assertEqual(t.count(' Type '), 11)

    def test_detail_shows_origin_and_type(self):
        t = text(self.client.get('/breads/anadama-bread/'))
        self.assertRegex(t, r'Origin United States \(New England\)')
        self.assertRegex(t, r'Type Yeast bread')


class LocationTests(TestCase):
    def test_all_locations_open(self):
        self.assertEqual(self.client.get('/locations/').status_code, 200)
        for slug in LOCATIONS:
            self.assertEqual(self.client.get(f'/locations/{slug}/').status_code, 200, slug)

    def test_opening_hours(self):
        t = text(self.client.get('/locations/reykjavik/'))
        self.assertIn('Opening hours', t)
        self.assertRegex(t, r'MON\s*:\s*9 a\.m\.\s*-\s*6 p\.m\.')
        self.assertRegex(t, r'SUN\s*:\s*Closed')

    def status_at(self, when):
        with mock.patch('bakerydemo.locations.models.datetime') as clock:
            clock.now.return_value = when
            t = text(self.client.get('/locations/reykjavik/'))
        if 'This location is currently open' in t:
            return 'open'
        if 'Sorry, this location is currently closed' in t:
            return 'closed'
        return None

    def test_open_status_message(self):
        self.assertEqual(self.status_at(datetime(2026, 12, 7, 12, 0)), 'open')     # Mon, inside 9-18
        self.assertEqual(self.status_at(datetime(2026, 12, 7, 20, 0)), 'closed')   # Mon, after closing
        self.assertEqual(self.status_at(datetime(2026, 12, 13, 12, 0)), 'closed')  # Sun, closed all day
        # Legacy behaviour, kept as-is: day codes TUES/THUR never match TUE/THU,
        # so Tuesday shows closed even inside 9-20. See notes/keep.md.
        self.assertEqual(self.status_at(datetime(2026, 12, 8, 12, 0)), 'closed')


class SearchTests(TestCase):
    def search(self, q):
        return detail_links(self.client.get('/search/', {'q': q}))

    def test_finds_posts_breads_and_locations(self):
        self.assertEqual(self.search('bread'), {
            '/breads/bagel/', '/breads/black-bread/',
            '/blog/bread-circuses/', '/blog/icelandic-baking/',
            '/blog/joy-baking-soda/', '/blog/sliced-bread/',
        })
        self.assertEqual(self.search('yeast'), {'/blog/wild-yeast/'})
        self.assertEqual(self.search('reykjavik'), {'/locations/reykjavik/'})

    def test_no_results(self):
        r = self.client.get('/search/', {'q': 'zzzz'})
        self.assertIn('No results found', text(r))
        self.assertEqual(detail_links(r), set())


class ContactTests(TestCase):
    def test_form_fields(self):
        page = self.client.get('/contact-us/').content.decode()
        for name in ['subject', 'your_name', 'your_email', 'purpose', 'body']:
            self.assertRegex(page, rf'name="{name}"', name)
        for purpose in ['Comment', 'Question', 'Feedback']:
            self.assertIn(f'value="{purpose}"', page)

    def test_submit_shows_thanks(self):
        r = self.client.post('/contact-us/', {
            'subject': 'test', 'your_name': 'Tester', 'your_email': 't@example.com',
            'purpose': 'Comment', 'body': 'hello',
        })
        self.assertEqual(r.status_code, 200)
        t = text(r)
        self.assertIn('Thanks!', t)
        self.assertIn("We've received your message and will get back to you shortly.", t)


class ApiTests(TestCase):
    snapshot = json.loads((Path(__file__).parent / 'api_snapshot.json').read_text(encoding='utf-8'))

    def test_responses_unchanged(self):
        for url, expected in self.snapshot.items():
            with self.subTest(url=url):
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json(), expected)

    def test_limit_max_20(self):
        r = self.client.get('/api/v2/pages/', {'limit': 21})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(r.json(), {'message': 'limit cannot be higher than 20'})


class DataTests(TestCase):
    def test_real_db_counts(self):
        # Reads the real DB file directly (not the test copy).
        db = sqlite3.connect(f'file:{settings.REAL_DB_PATH}?mode=ro', uri=True)
        counts = {t: db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in [
            'wagtailcore_page', 'wagtailimages_image', 'wagtaildocs_document',
            'wagtailforms_formsubmission', 'taggit_tag',
        ]}
        db.close()
        self.assertEqual(counts, {
            'wagtailcore_page': 31, 'wagtailimages_image': 37, 'wagtaildocs_document': 0,
            'wagtailforms_formsubmission': 1, 'taggit_tag': 13,
        })


class PageTextTests(TestCase):
    """Visible text of every live page (page bodies included), clock fixed to Mon 12:00."""
    snapshot = json.loads((Path(__file__).parent / 'pages_snapshot.json').read_text(encoding='utf-8'))

    def test_page_text_unchanged(self):
        with mock.patch('bakerydemo.locations.models.datetime') as clock:
            clock.now.return_value = datetime(2026, 12, 7, 12, 0)
            for path, expected in self.snapshot.items():
                with self.subTest(path=path):
                    r = self.client.get(path)
                    self.assertEqual(r.status_code, 200)
                    self.assertEqual(text(r).strip(), expected)
