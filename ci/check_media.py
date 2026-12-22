"""Exercise the temporary Compose stack created by GitHub Actions."""
import base64
import json
import secrets
from urllib.request import Request, urlopen

BASE = 'http://127.0.0.1:9000'
PNG = ('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk'
       '+A8AAQUBAScY42YAAAAASUVORK5CYII=')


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
    cat = post('/api/cats/', {
        'name': 'Mika', 'color': '#ffffff', 'birth_year': 2022,
        'image': 'data:image/png;base64,' + PNG,
    }, token)
    with urlopen(BASE + cat['image_url'], timeout=10) as response:
        if response.read() != base64.b64decode(PNG):
            raise RuntimeError('Uploaded image differs from the original')


if __name__ == '__main__':
    main()
