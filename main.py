# poc/main.py
import os
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from itsdangerous import URLSafeSerializer, BadSignature
from dotenv import load_dotenv

from auth import get_client, verify_password
from superset_client import fetch_guest_token_for_client

load_dotenv()

app = FastAPI()
app.mount('/static', StaticFiles(directory=os.path.join(os.path.dirname(__file__), 'static')), name='static')
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), 'templates'))
_signer = URLSafeSerializer(os.getenv('SESSION_SECRET', 'dev-secret'), salt='session')

SUPERSET_URL = os.getenv('SUPERSET_URL', 'http://localhost:8088')
# URL used by the browser to load the embedded iframe — may differ from SUPERSET_URL
# (e.g. internal Docker host vs. publicly reachable address)
SUPERSET_PUBLIC_URL = os.getenv('SUPERSET_PUBLIC_URL', SUPERSET_URL)

DASHBOARDS = [
    {'label': 'Náklady',      'embed_id': os.getenv('SUPERSET_EMBED_ID_1', '')},
    {'label': 'Logistika',    'embed_id': os.getenv('SUPERSET_EMBED_ID_3', '')},
    {'label': 'Dopravcovia',  'embed_id': os.getenv('SUPERSET_EMBED_ID_4', '')},
    {'label': 'Zákazníci',    'embed_id': os.getenv('SUPERSET_EMBED_ID_2', '')},
]


def _get_session(request: Request) -> dict | None:
    cookie = request.cookies.get('session')
    if not cookie:
        return None
    try:
        return _signer.loads(cookie)
    except BadSignature:
        return None


@app.get('/', response_class=RedirectResponse)
def root():
    return RedirectResponse('/login', status_code=302)


@app.get('/login', response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse('login.html', {'request': request, 'error': None})


@app.post('/login', response_class=HTMLResponse)
def login_submit(request: Request, username: str = Form(...), password: str = Form(...)):
    if not verify_password(username, password):
        return templates.TemplateResponse('login.html', {
            'request': request,
            'error': 'Nesprávne meno alebo heslo.',
        })
    session_data = _signer.dumps({'client_id': username})
    response = RedirectResponse('/dashboard', status_code=302)
    response.set_cookie('session', session_data, httponly=True, samesite='lax')
    return response


@app.get('/dashboard', response_class=HTMLResponse)
def dashboard(request: Request):
    session = _get_session(request)
    if not session:
        return RedirectResponse('/login', status_code=302)
    client = get_client(session['client_id'])
    if not client:
        return RedirectResponse('/login', status_code=302)
    guest_token = fetch_guest_token_for_client(client['client_key'])
    return templates.TemplateResponse('dashboard.html', {
        'request': request,
        'client_name': client['name'],
        'guest_token': guest_token,
        'superset_url': SUPERSET_PUBLIC_URL,
        'dashboards': DASHBOARDS,
    })


@app.get('/logout', response_class=RedirectResponse)
def logout():
    response = RedirectResponse('/login')
    response.delete_cookie('session')
    return response
