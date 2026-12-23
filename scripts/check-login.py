#!/usr/bin/env python3
"""Verify extensions.gnome.org login credentials without uploading anything.

Usage: EXT_USERNAME=... EXT_PASSWORD=... python3 check-login.py
This script only logs in and stops; it never calls the upload endpoint.
"""
import http.cookiejar
import os
import re
import sys
import urllib.parse
import urllib.request

SITE = 'https://extensions.gnome.org'

user = os.environ.get('EXT_USERNAME', '')
pw = os.environ.get('EXT_PASSWORD', '')
if not user or not pw:
    print('missing EXT_USERNAME/EXT_PASSWORD')
    sys.exit(2)

cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [('User-Agent', 'Mozilla/5.0 (X11; Linux x86_64)')]

r = op.open(SITE + '/accounts/login/')
csrf = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', r.read().decode()).group(1)
data = urllib.parse.urlencode({
    'csrfmiddlewaretoken': csrf,
    'username': user,
    'password': pw,
    'next': '/',
}).encode()
req = urllib.request.Request(SITE + '/accounts/login/', data=data, method='POST')
req.add_header('Referer', SITE + '/accounts/login/')
req.add_header('Origin', SITE)
r = op.open(req)
body = r.read().decode('utf-8', 'replace')
if 'logout' not in body.lower():
    print('login failed')
    sys.exit(1)

print('login ok; no upload performed')
