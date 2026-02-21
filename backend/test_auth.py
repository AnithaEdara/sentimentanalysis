import json
import urllib.request

BASE = 'http://localhost:5000'

def post(path, payload):
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(BASE+path, data=data, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req) as res:
        return res.read().decode('utf-8')

if __name__ == '__main__':
    try:
        print('Registering user testuser...')
        r = post('/register', {'username':'testuser','password':'pass123','role':'customer'})
        print('Register response:', r)
    except Exception as e:
        print('Register error:', e)
    try:
        print('Logging in user testuser...')
        r = post('/login', {'username':'testuser','password':'pass123'})
        print('Login response:', r)
    except Exception as e:
        print('Login error:', e)
