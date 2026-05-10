# poc/tests/test_superset_client.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from dotenv import load_dotenv
load_dotenv()

from superset_client import get_access_token, get_csrf_token, get_guest_token

def test_get_access_token():
    token = get_access_token()
    assert isinstance(token, str)
    assert len(token) > 20

def test_get_csrf_token():
    access_token = get_access_token()
    csrf = get_csrf_token(access_token)
    assert isinstance(csrf, str)
    assert len(csrf) > 10

_EMBED_IDS = [os.getenv(f'SUPERSET_EMBED_ID_{i}') for i in range(1, 5) if os.getenv(f'SUPERSET_EMBED_ID_{i}')]

def test_get_guest_token_novum():
    access = get_access_token()
    csrf = get_csrf_token(access)
    guest = get_guest_token(access, csrf, client_key='01970da7-c0ab-7307-9037-aba9e8154929', embed_ids=_EMBED_IDS)
    assert isinstance(guest, str)
    assert len(guest) > 20

def test_get_guest_token_empty():
    access = get_access_token()
    csrf = get_csrf_token(access)
    guest = get_guest_token(access, csrf, client_key='81f426e01386c542e1f6e46a94b91dd3', embed_ids=_EMBED_IDS)
    assert isinstance(guest, str)
