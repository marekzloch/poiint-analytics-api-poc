# poc/superset_client.py
import os
import httpx
from dotenv import load_dotenv

load_dotenv()

_BASE = os.getenv('SUPERSET_URL', 'http://localhost:8088')
_USER = os.getenv('SUPERSET_ADMIN_USER', 'admin')
_PASS = os.getenv('SUPERSET_ADMIN_PASSWORD', 'admin')


def get_access_token() -> str:
    r = httpx.post(f'{_BASE}/api/v1/security/login', json={
        'username': _USER,
        'password': _PASS,
        'provider': 'db',
        'refresh': False,
    })
    r.raise_for_status()
    return r.json()['access_token']


def get_csrf_token(access_token: str) -> str:
    r = httpx.get(
        f'{_BASE}/api/v1/security/csrf_token/',
        headers={'Authorization': f'Bearer {access_token}'},
    )
    r.raise_for_status()
    return r.json()['result']


def get_guest_token(access_token: str, csrf_token: str,
                    client_key: str, embed_ids: list[str]) -> str:
    r = httpx.post(
        f'{_BASE}/api/v1/security/guest_token/',
        headers={
            'Authorization': f'Bearer {access_token}',
            'X-CSRFToken': csrf_token,
            'Referer': _BASE,
        },
        json={
            'user': {'username': client_key, 'first_name': 'Client', 'last_name': ''},
            'resources': [{'type': 'dashboard', 'id': eid} for eid in embed_ids],
            'rls': [{'clause': f"client_key = '{client_key}'"}],
        },
    )
    r.raise_for_status()
    return r.json()['token']


def fetch_guest_token_for_client(client_key: str) -> str:
    """Single call convenience wrapper used by main.py."""
    embed_ids = [
        os.getenv(f'SUPERSET_EMBED_ID_{i}')
        for i in range(1, 5)
        if os.getenv(f'SUPERSET_EMBED_ID_{i}')
    ]
    access = get_access_token()
    csrf = get_csrf_token(access)
    return get_guest_token(access, csrf, client_key, embed_ids)
