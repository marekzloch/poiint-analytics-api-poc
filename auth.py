# poc/auth.py
from typing import Optional

_CLIENTS = {
    'novum': {
        'password': 'demo123',
        'client_key': '01970da7-c0ab-7307-9037-aba9e8154929',
        'name': 'Novum Shop s.r.o.',
    },
    'empty': {
        'password': 'demo123',
        'client_key': '81f426e01386c542e1f6e46a94b91dd3',
        'name': 'TestShop s.r.o.',
    },
}

def get_client(username: str) -> Optional[dict]:
    return _CLIENTS.get(username)

def verify_password(username: str, password: str) -> bool:
    client = get_client(username)
    return client is not None and client['password'] == password
