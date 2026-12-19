from integrations import ai_reply,push
import os,json,hmac,hashlib,time,sqlite3,urllib.request,base64,threading
from flask import Flask,request,jsonify,send_file,Response
app=Flask(__name__); lock=threading.RLock()
DB=os.getenv('DB_PATH','panilo.db'); TOKEN=os.getenv('META_TOKEN',''); PHONE=os.getenv('META_PHONE_ID',''); SECRET=os.getenv('META_APP_SECRET',''); VERIFY=os.getenv('META_VERIFY_TOKEN',''); VERSION=os.getenv('META_API_VERSION','v23.0'); PASSWORD=os.getenv('ADMIN_PASSWORD','')
def db():
 c=sqlite3.connect(DB); c.execute('create table if not exists state(id integer primary key, data text)'); c.execute('create table if not exists devices(token text primary key)'); c.execute('create table if not exists seen(id text primary key)'); return c
def load():
 with db() as c:
  r=c.execute('select data from state where id=1').fetchone(); return json.loads(r[0]) if r else None
def save(s):
 with db() as c:c.execute('insert or replace into state values(1,?)',(json.dumps(s),))
def send(phone,text):
 if not TOKEN or not PHONE:raise ValueError('Configura Meta')
 req=urllib.request.Request(f'https://graph.facebook.com/{VERSION}/{PHONE}/messages',data=json.dumps({'messaging_product':'whatsapp','to':phone,'type':'text','text':{'body':text}}).encode(),headers={'Authorization':'Bearer '+TOKEN,'Content-Type':'application/json'})
 with urllib.request.urlopen(req,timeout=15) as r:return json.load(r)
@app.before_request
def auth():
 if request.path=='/webhook':return
 a=request.authorization
 if not PASSWORD or not a or a.username!='admin' or not hmac.compare_digest(a.password or '',PASSWORD):return Response('Acceso restringido',401,{'WWW-Authenticate':'Basic realm="PANILO"'})
 if request.method=='POST' and not request.is_json:return jsonify(error='JSON requerido'),415
@app.get('/')
def index():return send_file('index.html',max_age=0)
@app.get('/logo.png')
def logo():return send_file('logo.png')
@app.get('/api/state')
def state():return jsonify(load())
@app.post('/api/state')
def update():
 with lock:
  s=request.json; old=load()
  if old and s.get('_rev')!=old.get('_rev'):return jsonify(error='Datos cambiaron; recarga antes de editar'),409
  s['_rev']=int(s.get('_rev',0))+1;save(s);return jsonify(s)
@app.get('/api/status')
def status():return jsonify(configured=bool(TOKEN and PHONE and SECRET and VERIFY),ai=bool(os.getenv('OPENAI_API_KEY')),push=bool(os.getenv('FIREBASE_SERVICE_ACCOUNT_JSON')))
@app.post('/api/device')
def device():
 t=request.json.get('token','')
 if not isinstance(t,str) or not 20<len(t)<4096:return jsonify(error='Token invalido'),400
 with db() as c:c.execute('insert or ignore into devices values(?)',(t,))
 return jsonify(ok=True)
@app.post('/api/send')
def manual():
 with lock:
  s=load(); c=next((x for x in s['clients'] if x['id']==request.json.get('id')),None) if s else None
  if not c or time.time()-c.get('lastInbound',0)>=86400:return jsonify(error='Fuera de ventana de 24 horas o cliente sin mensaje entrante'),400
  t=str(request.json.get('text','')).strip()
  if not t or len(t)>4096:return jsonify(error='Mensaje invalido'),400
  try:send(c['phone'],t)
  except Exception:return jsonify(error='Meta rechazo el envio o no respondio'),502
  c['messages'].append({'text':t,'type':'agent','time':time.strftime('%Y-%m-%d %H:%M')});c['status']='Atendido';s['_rev']+=1;save(s);return jsonify(s)
@app.get('/webhook')
def verify():
 if VERIFY and request.args.get('hub.mode')=='subscribe' and hmac.compare_digest(request.args.get('hub.verify_token',''),VERIFY):return request.args.get('hub.challenge','')
 return '',403
@app.post('/webhook')
def hook():
 raw=request.get_data();sig='sha256='+hmac.new(SECRET.encode(),raw,hashlib.sha256).hexdigest()
 if not SECRET or not hmac.compare_digest(sig,request.headers.get('X-Hub-Signature-256','')):return '',403
 with lock:
  s=load()
  if not s:return '',503
  for entry in request.json.get('entry',[]):
   for change in entry.get('changes',[]):
    v=change.get('value',{})
    if v.get('metadata',{}).get('phone_number_id')!=PHONE:continue
    for m in v.get('messages',[]):
     if m.get('type')!='text':continue
     with db() as conn:
      if conn.execute('select 1 from seen where id=?',(m['id'],)).fetchone():continue
      conn.execute('insert into seen values(?)',(m['id'],))
     p=m['from'];t=m['text']['body'];c=next((x for x in s['clients'] if x['phone']==p),None)
     if not c:
      c={'id':str(time.time_ns()),'name':p,'phone':p,'tag':'WhatsApp','status':'Bot','messages':[]};s['clients'].append(c)
     c['lastInbound']=int(m.get('timestamp',time.time()));c['messages'].append({'text':t,'type':'in','time':time.strftime('%Y-%m-%d %H:%M')})
     if t.strip().lower() in ('3','asesor','baja','stop') or c['status']=='Atendido':c['status']='Atendido'
     elif s['settings']['bot'] and time.time()-c['lastInbound']<86400:
      r=next((x['detail'] for x in s['rules'] if x['name'].strip().lower()==t.strip().lower()),s['settings']['fallback'])
      if s['settings'].get('ai') and not any(x['name'].strip().lower()==t.strip().lower() for x in s['rules']):
       try:r=ai_reply(s,c) or r
       except Exception:app.logger.warning('AI unavailable; using fallback')
      try:send(p,r);c['messages'].append({'text':r,'type':'bot','time':time.strftime('%Y-%m-%d %H:%M')});c['status']='Bot'
      except Exception:c['status']='Pendiente'
     else:c['status']='Pendiente'
     s['_rev']+=1;save(s)
     with db() as conn:tokens=[x[0] for x in conn.execute('select token from devices')]
     try:push(tokens)
     except Exception:app.logger.warning('Push unavailable')
 return '',200
