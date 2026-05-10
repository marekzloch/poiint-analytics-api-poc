# poc/tests/test_main.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app, follow_redirects=False)

def test_root_redirects_to_login():
    r = client.get('/')
    assert r.status_code == 302
    assert r.headers['location'] == '/login'

def test_login_page_loads():
    r = client.get('/login')
    assert r.status_code == 200
    assert b'login' in r.content.lower()

def test_login_wrong_password():
    r = client.post('/login', data={'username': 'novum', 'password': 'wrong'})
    assert r.status_code == 200
    assert 'nesprávne' in r.text.lower()

def test_login_unknown_user():
    r = client.post('/login', data={'username': 'nobody', 'password': 'x'})
    assert r.status_code == 200
    assert 'nesprávne' in r.text.lower()

def test_dashboard_without_session_redirects():
    r = client.get('/dashboard')
    assert r.status_code == 302
    assert r.headers['location'] == '/login'
