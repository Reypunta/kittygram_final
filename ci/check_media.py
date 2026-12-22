"""Exercise the temporary Compose stack created by GitHub Actions."""

import base64
import json
import secrets
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:9000'
PNG = (
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
    '+A8AAQUBAScY42YAAAAASUVORK5CYII='
)


def post(path, payload, token=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = f'Token {token}'
    request = Request(BASE + path, json.dumps(payload).encode(), headers)
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def main():
    credentials = {
        'username': 'ci_' + secrets.token_hex(6),
        'password': secrets.token_urlsafe(24),
    }
    post('/api/users/', credentials)
    token = post('/api/token/login/', credentials)['auth_token']
    for page, stylesheet in (
        ('/admin/login/', '/static/admin/css/base.css'),
        ('/api/', '/static/rest_framework/css/default.css'),
    ):
        request = Request(
            BASE + page,
            headers={
                'Accept': 'text/html',
                'Authorization': f'Token {token}',
            },
        )
        with urlopen(request, timeout=10) as response:
            if stylesheet.encode() not in response.read():
                raise RuntimeError(f'Missing stylesheet link on {page}')
        with urlopen(BASE + stylesheet, timeout=10) as response:
            if response.headers.get_content_type() != 'text/css' or not response.read():
                raise RuntimeError(f'Invalid stylesheet at {stylesheet}')
    cat = post(
        '/api/cats/',
        {
            'name': 'Mika',
            'color': '#ffffff',
            'birth_year': 2022,
            'image': 'data:image/png;base64,' + PNG,
        },
        token,
    )
    request = Request(BASE + '/api/cats/', headers={'Authorization': f'Token {token}'})
    with urlopen(request, timeout=10) as response:
        cards = json.load(response)['results']
    card = next(item for item in cards if item['id'] == cat['id'])
    with urlopen(BASE + card['image_url'], timeout=10) as response:
        if response.headers.get('Server') != 'nginx':
            raise RuntimeError('Expected an unversioned nginx Server header')
        if response.read() != base64.b64decode(PNG):
            raise RuntimeError('Uploaded image differs from the original')


if __name__ == '__main__':
    main()
