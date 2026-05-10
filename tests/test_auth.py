# poc/tests/test_auth.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from auth import get_client, verify_password

def test_novum_client_exists():
    client = get_client('novum')
    assert client is not None
    assert client['name'] == 'Novum Shop s.r.o.'
    assert client['client_key'] == 'c96589eefb0828c07179095bcd0cef5f'

def test_empty_client_exists():
    client = get_client('empty')
    assert client is not None
    assert client['client_key'] == '81f426e01386c542e1f6e46a94b91dd3'

def test_verify_correct_password():
    assert verify_password('novum', 'demo123') is True

def test_verify_wrong_password():
    assert verify_password('novum', 'wrong') is False

def test_unknown_client():
    assert get_client('nobody') is None
