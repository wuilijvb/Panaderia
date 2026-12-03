"""Pruebas HTTP reales con BD y servidor temporales. Python 3, sin paquetes externos."""
import http.cookiejar, json, os, pathlib, re, secrets, socket, sqlite3, subprocess, sys, tempfile, time, urllib.request, urllib.error

root = pathlib.Path(__file__).resolve().parents[1]
php = sys.argv[1] if len(sys.argv)>1 else 'php'
count = 0
def check(condition, label):
    global count
    if not condition: raise AssertionError(label)
    count += 1
    print('OK', label)

with tempfile.TemporaryDirectory(prefix='miga-test-') as temp:
    dbpath = str(pathlib.Path(temp)/'test.sqlite')
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); port=sock.getsockname()[1]
    base=f'http://127.0.0.1:{port}/'
    env=dict(os.environ, BAKERY_DB=dbpath, BAKERY_SESSIONS=str(pathlib.Path(temp)/'sessions'))
    with open(pathlib.Path(temp)/'server.log','w') as log:
        server=subprocess.Popen([php,'-S',f'127.0.0.1:{port}','router.php'],cwd=root,env=env,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            def client():
                c=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
                for _ in range(60):
                    try: html=c.open(base).read().decode(); break
                    except urllib.error.URLError: time.sleep(.1)
                token=re.search(r'name="csrf-token" content="([^"]+)"',html)[1]
                return c, token
            admin, token=client()
            def request(path, method='GET', body=None, who=None, csrf=None):
                c,t=who or (admin,token)
                headers={'Content-Type':'application/json','X-CSRF-Token':csrf if csrf is not None else t}
                req=urllib.request.Request(base+'api/'+path,data=None if body is None else json.dumps(body).encode(),headers=headers,method=method)
                try:
                    r=c.open(req);return r.status,json.loads(r.read())
                except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
            check(request('products')[0]==401,'anónimo rechazado')
            direct=admin.open(base+'api.php?resource=auth/me')
            check(direct.status==200 and json.loads(direct.read())['needs_setup'],'API directa compatible con XAMPP')
            password=secrets.token_urlsafe(20)
            check(request('setup','POST',{'name':'Pruebas Admin','username':'testadmin','password':password})[0]==201,'primer administrador')
            check(request('categories','POST',{'name':'Prueba'},csrf='invalid')[0]==403,'CSRF inválido')
            check(request('auth/login','POST',{'username':'testadmin','password':'incorrecta'})[0]==401,'login inválido')
            check(request('auth/login','POST',{'username':'testadmin','password':password})[0]==200,'login válido')
            check(request('users','POST',{'name':'Cajero Test','username':'cashier','password':password,'role':'Cajero'})[0]==201,'alta de cajero')
            cashier=client()
            check(request('auth/login','POST',{'username':'cashier','password':password},cashier)[0]==200,'login cajero')
            check(request('users',who=cashier)[0]==403,'permisos de usuarios')
            check(request('products','POST',{},cashier)[0]==403,'cajero no crea productos')
            product=request('products')[1]['data'][0]; pid=product['id']; stock=product['stock']
            check(request('production','POST',{'product_id':pid,'quantity':5})[0]==201,'horneado')
            check(request(f'products/{pid}')[1]['stock']==stock+5,'horneado incrementa stock')
            def sale(qty=2):return {'request_key':secrets.token_hex(16),'items':[{'id':pid,'quantity':qty}],'payment':'Efectivo','paid_cents':100000}
            payload=sale(); status,s=request('sales','POST',payload)
            check(status==201 and s['total_cents']==product['price_cents']*2,'venta e importes')
            check(request('sales','POST',payload)[1]['id']==s['id'],'idempotencia')
            altered=dict(payload,paid_cents=100001)
            check(request('sales','POST',altered)[0]==422,'clave con contenido diferente')
            check(request('sales','POST',sale(10000))[0]==422,'sin stock')
            check(request('sales','POST',sale(0))[0]==422,'cantidad cero')
            poor=sale();poor['paid_cents']=0
            check(request('sales','POST',poor)[0]==422,'efectivo insuficiente')
            check(request(f"sales/{s['id']}",who=cashier)[0]==404,'cajero no ve ticket ajeno')
            check(not request('sales',who=cashier)[1]['data'],'cajero no lista ventas ajenas')
            check(request(f"sales/{s['id']}/cancel",'POST',{'reason':'Prueba cancelación'},cashier)[0]==403,'cajero no cancela')
            check(request(f"sales/{s['id']}/cancel",'POST',{'reason':'Prueba cancelación'})[0]==200,'cancelación administrador')
            check(request(f"sales/{s['id']}/cancel",'POST',{'reason':'Repetida prueba'})[0]==422,'cancelación única')
            check(request(f'products/{pid}')[1]['stock']==stock+5,'reposición exacta')
            # Falla real DESPUÉS de insertar venta y partida, durante movimiento.
            db=sqlite3.connect(dbpath)
            before=db.execute('SELECT COUNT(*) FROM sales').fetchone()[0]
            db.execute("CREATE TRIGGER injected_failure BEFORE INSERT ON inventory_movements WHEN NEW.type='venta' BEGIN SELECT RAISE(ABORT,'test failure'); END");db.commit()
            check(request('sales','POST',sale())[0]==500,'fallo intermedio provocado')
            check(db.execute('SELECT COUNT(*) FROM sales').fetchone()[0]==before and request(f'products/{pid}')[1]['stock']==stock+5,'rollback de cabecera partidas y stock')
            db.execute('DROP TRIGGER injected_failure');db.commit()
            check(request('sales','POST',sale(),cashier)[0]==201,'venta cajero tras rollback')
            check(request('reports/sales')[0]==200 and request('dashboard/series')[0]==200,'reportes y gráficas')
            check(request('production/close','POST',{'confirm':True},cashier)[0]==403,'cajero no cierra')
            check(request('production/close','POST',{})[0]==422,'cierre exige confirmación')
            check(request('production/close','POST',{'confirm':True})[0]==200,'cierre y merma')
            check(request(f'products/{pid}')[1]['stock']==0,'stock cerrado en cero')
            report=request('reports/production-waste')[1]['data']
            check(next(x for x in report if x['id']==pid)['wasted']==stock+3,'merma exacta y reporte')
            check(request('production/close','POST',{'confirm':True})[0]==422,'cierre no duplicado')
            check(request('production','POST',{'product_id':pid,'quantity':1})[0]==422,'horneado bloqueado después del cierre')
            check(request('sales','POST',sale())[0]==422,'venta bloqueada después del cierre')
            check(request('auth/logout','POST',{})[0]==200 and request('products')[0]==401,'logout invalida acceso')
            db.close()
            print(f'RESULTADO: {count} comprobaciones aprobadas')
        finally:
            server.terminate();server.wait(timeout=10)
