import json, urllib.request, jwt
BASE='http://localhost:5000'
login_req=json.dumps({'username':'demo_customer','password':'custpass'}).encode()
req=urllib.request.Request(BASE+'/login',data=login_req,headers={'Content-Type':'application/json'})
res=urllib.request.urlopen(req).read().decode()
print('login raw:', res)
js=json.loads(res)
token=js['token']
print('token:', token)
print('decoded payload:', jwt.decode(token,'dev-secret-key',algorithms=['HS256']))
