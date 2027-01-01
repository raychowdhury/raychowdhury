from datetime import datetime,timedelta
import json
import unittest
from unittest.mock import patch
from xml.etree.ElementTree import fromstring
import build
from room import render

DATA=json.loads((build.HERE/'sample.json').read_text())
class Studio(unittest.TestCase):
    def test_scene(self):
        for sky in ('day','sunset','night'):
            for weather in ('CLEAR','SNOW','RAIN','FOG','STORM','PARTLY CLOUDY'):
                s=render(dict(DATA,sky=sky,weather=weather))
                tree=fromstring(s)
                self.assertEqual(tree.get('viewBox'),'0 0 576 258')
                self.assertNotIn('<script',s)
                self.assertNotIn('href=',s)
                self.assertIn('prefers-reduced-motion',s)
                self.assertIn(weather,s)
                self.assertIn('ccd3ab3',s)
    def test_escape(self):
        s=render(dict(DATA,commits=[('x<&','1234567')]*3,languages=['C&<>']))
        fromstring(s)
        self.assertIn('x&lt;&amp;',s)
    def test_repeatable(self):
        self.assertEqual(render(DATA),render(DATA))
    def test_weather_codes(self):
        self.assertEqual([build.conditions(x) for x in [0,2,3,48,63,73,85,95]],['CLEAR','PARTLY CLOUDY','CLOUDY','FOG','RAIN','SNOW','SNOW','STORM'])
    def test_sunset(self):
        fixture={'current':{'is_day':0,'temperature_2m':42.8,'weather_code':3},'daily':{'sunrise':['2026-12-31T07:20'],'sunset':['2026-12-31T16:38']}}
        with patch('build.getjson',return_value=fixture):
            now=datetime(2026,12,31,17,0,tzinfo=build.NY)
            self.assertEqual(build.sky(now),dict(temp=43,weather='CLOUDY',sky='sunset'))
    def test_no_weather(self):
        with patch('build.getjson',side_effect=OSError):
            self.assertEqual(build.sky(datetime(2026,12,31,22,tzinfo=build.NY)),dict(sky='night',weather='NIGHT',temp=None))
    def test_calendar(self):
        start=datetime(2026,1,1)
        html=''.join(f'<td data-level="{int(i<3 or i==8)}" data-date="{start+timedelta(days=i):%Y-%m-%d}"></td>' for i in range(365))
        self.assertEqual(build.calendar(html),dict(active=4,best=3,ending='2026-12-31'))
        self.assertEqual(build.calendar('missing'),{})
        self.assertNotIn('Active days',build.stats(dict(repos=2,followers=1)))
        fromstring(build.stats(DATA))
    def test_github_scope(self):
        def fixture(url):
            if '/repos?' in url:
                return [dict(name=n,private=n=='secret',fork=n=='external',size=1,language='Python')
                        for n in ('secret','external',build.USER,'a','b','c')]
            if '/commits?' in url:
                name=url.split('/')[-2]
                self.assertIn(name,('a','b','c'))
                return [dict(sha=name*40,commit={'committer':{'date':'2026-11-01T12:00:00Z'}})]
            return dict(public_repos=5,followers=8)
        with patch('build.getjson',side_effect=fixture),patch('build.fetch',return_value=''),patch('build.sky',return_value={}):
            data=build.public_data()
            self.assertEqual(data['languages'],['PY'])
            self.assertEqual(sorted(n[0] for n in data['commits']),['a','b','c'])
    def test_unavailable_commits(self):
        with patch('build.getjson',side_effect=[dict(public_repos=5,followers=1),[]]):
            with self.assertRaises(RuntimeError): build.public_data()
