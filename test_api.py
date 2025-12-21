import urllib.request, urllib.error, json, sys

BASE = 'http://127.0.0.1:5000'

def req(path, method='GET', data=None, headers=None):
    url = BASE + path
    data_bytes = None
    if data is not None:
        data_bytes = json.dumps(data).encode('utf-8')
    req = urllib.request.Request(url, data=data_bytes, method=method)
    req.add_header('Content-Type', 'application/json')
    if headers:
        for k,v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.getcode(), json.loads(resp.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode('utf-8')
            return e.code, json.loads(body)
        except Exception:
            return e.code, {'error': str(e)}
    except Exception as e:
        return None, {'error': str(e)}

if __name__ == '__main__':
    print('Listing students (before):')
    code, body = req('/api/students')
    print(code, body)

    print('\nLogging in as admin...')
    code, body = req('/api/login', method='POST', data={'username':'admin','password':'admin123'})
    print(code, body)
    if code != 200:
        print('Login failed, aborting')
        sys.exit(1)
    token = body.get('token')

    print('\nCreating test student...')
    student = {
        'Dep':'CSE','Course':'SE','Year':'2023-2024','Semester':'Semester-1','StudentID':'TST001','Name':'Test Student',
        'Division':'A','Roll':'R001','Gender':'Male','Dob':'2000-01-01','Email':'test@example.com','Phone':'+1234567890','Address':'Addr','Teacher':'Mr X'
    }
    code, body = req('/api/students', method='POST', data=student, headers={'Authorization': 'Bearer '+token})
    print(code, body)

    print('\nListing students (after):')
    code, body = req('/api/students')
    print(code, body)
