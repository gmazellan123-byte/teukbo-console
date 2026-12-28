# 가상 기기에서 알림 켜기 → 시험 알림 → 닫았다 다시 열기 → 닫힌 상태 알림까지 실제로 눌러 확인
import json,re,subprocess,time,urllib.request,sys
import websocket
P='com.gmazellan.teukbo';O='/tmp/out/';n=0
def sh(*a,t=60):
    try:return subprocess.run(['adb',*a],capture_output=True,text=True,timeout=t,errors='replace').stdout
    except Exception as e:return 'ERR '+str(e)
def shot(k):
    global n;n+=1
    with open(f'{O}{n:02d}_{k}.png','wb') as f:f.write(subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
def tap(*names,tries=4):
    for q in range(tries):
        sh('shell','uiautomator','dump','/sdcard/u.xml');x=sh('shell','cat','/sdcard/u.xml')
        for k in ('Wait',)+names:
            m=re.search(r'text="'+k+r'"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x,re.I)
            if m:
                a=[int(v) for v in m.groups()];sh('shell','input','tap',str((a[0]+a[2])//2),str((a[1]+a[3])//2));print('  누름:',k)
                if k!='Wait':return True
                break
        time.sleep(4)
    print('  대화상자 글자:',[t for t in re.findall(r'text="([^"]+)"',x) if len(t)<80][:14]);return False
def ev(e,quiet=False):
    try:
        sh('forward','tcp:9222','localabstract:chrome_devtools_remote')
        t=[x for x in json.load(urllib.request.urlopen('http://127.0.0.1:9222/json',timeout=10)) if 'teukbo-console' in x['url'] and x['type']=='page'][0]
        w=websocket.create_connection(t['webSocketDebuggerUrl'],suppress_origin=True,timeout=40)
        w.send(json.dumps({'id':1,'method':'Runtime.evaluate','params':{'expression':e,'awaitPromise':True,'returnByValue':True,'userGesture':True}}))
        while True:
            r=json.loads(w.recv())
            if r.get('id')==1:w.close();return r['result'].get('result',{}).get('value',r['result'])
    except Exception as x:return 'ERR '+repr(x)
STATE="(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();return JSON.stringify({perm:Notification.permission,sub:s?new URL(s.endpoint).host:null,subbed,checked:$('push').checked,testHidden:$('test').hidden,msg:$('pushst').textContent,app})})()"
def notes():
    x=sh('shell','dumpsys','notification','--noredact');r=re.findall(r'pkg=(\S+).*?android\.title=\w+ \((.*?)\)',x,re.S);print('  알림창:',[q for q in r if 'teukbo' in q[0] or 'chrome' in q[0]])
def start():sh('shell','am','start','-W','-n',P+'/.Main')
TEST="(async()=>{$('test').click();await new Promise(r=>setTimeout(r,3500));const a=$('test').textContent;await new Promise(r=>setTimeout(r,3500));return a+' / '+$('pushst').textContent})()"
from PIL import Image
def look(k):
    shot(k);im=Image.open(f'{O}{n:02d}_{k}.png').convert('RGB');W,H=im.size;col=lambda y:'#%02x%02x%02x'%im.getpixel((14,y))
    print(' ',k,(W,H),'위',[col(y) for y in (3,50,100,130)],'아래',[col(H-y) for y in (3,30,60)],ev("JSON.stringify([innerHeight,screen.height,getComputedStyle(document.documentElement).getPropertyValue('--pb'),$('nav').offsetHeight,$('home').scrollHeight-$('home').clientHeight])"))

PERM='android.permission.POST_NOTIFICATIONS'
def app():return re.findall(r'POST_NOTIFICATIONS: granted=(\w+)',sh('shell','dumpsys','package',P))
def press(k):
    sh('logcat','-c');ev("go('menu')");time.sleep(1.5)
    x=ev("(()=>{const r=$('push').getBoundingClientRect(),v=window.visualViewport,q=devicePixelRatio;return [r.x+r.width/2,r.y+r.height/2,q,screen.height-innerHeight]})()")
    top=sh('shell','dumpsys','window','|','grep','-m1','statusBars');bar=43 if x[3]>20 else 0
    sh('shell','input','tap',str(int(x[0]*x[2])),str(int((x[1]+bar)*x[2])))
    for s in (1,2,3,5):
        time.sleep(1.5 if s<5 else 4);r=re.findall(r'(?:topResumedActivity|ResumedActivity).*?(\S+/\S+)',sh('shell','dumpsys','activity','activities'));print('   ',s,r[:1])
    shot(k)
def crash():print('  충돌:',[l[:170] for l in sh('logcat','-d','-b','crash').splitlines() if 'teukbo' in l or 'Exception' in l][:6])
print('sdk',sh('shell','getprop','ro.build.version.sdk').strip(),'chrome',sh('shell','dumpsys','package','com.android.chrome').split('versionName=')[1][:14])
sh('shell','cmd','overlay','enable-exclusive','--category','com.android.internal.systemui.navbar.threebutton')
C='com.android.chrome'
U='https://teukbo-console.gmazellan123.workers.dev/'
def ui():
    sh('shell','uiautomator','dump','/sdcard/u.xml');return [t for t in re.findall(r'text="([^"]+)"',sh('shell','cat','/sdcard/u.xml')) if len(t)<90][:22]
print('--- 크롬에서 먼저 차단')
sh('shell','am','start','-a','android.intent.action.VIEW','-d',U,C);time.sleep(15);tap('Allow while visiting the site','No thanks',tries=2);time.sleep(5)
print(ev(STATE));ev("(()=>{Notification.requestPermission()})()");time.sleep(5);shot('block');tap('Block','Never allow','Don.t allow',tries=2);time.sleep(3);print('차단 후',ev(STATE))
sh('shell','input','keyevent','HOME');sh('shell','am','force-stop',C)
def launch(k):
    start();time.sleep(8);tap('Allow',tries=2);time.sleep(18);print(k,app(),ev(STATE),ev("String(twa())"));shot(k)
launch('A앱실행')
for q in (1,2):
    print('누름',q);press('p%d'%q);tap('Allow',tries=1);time.sleep(14);print('  결과',app(),ev(STATE));shot('q%d'%q)
print('--- 앱만 지우고 다시 설치');sh('uninstall',P);sh('shell','am','force-stop',C);sh('install','android/teukbo-console.apk');launch('B재설치')
print('--- 앱 지우고, 크롬 사이트 초기화, 다시 설치');sh('uninstall',P);sh('shell','am','force-stop',C)
sh('shell','am','start','-a','android.intent.action.VIEW','-d','chrome://version',C);time.sleep(6)
print(sh('shell','am','start','-n',C+'/org.chromium.chrome.browser.settings.SettingsActivity','--es','show_fragment','org.chromium.components.browser_ui.site_settings.AllSiteSettings')[-200:]);time.sleep(5);shot('all');print(ui())
tap('teukbo-console.gmazellan123.workers.dev','gmazellan123.workers.dev',tries=2);time.sleep(3);shot('site');print(ui())
if tap('Delete &amp; reset','Delete and reset','Clear &amp; reset','Delete data and reset permissions',tries=2):time.sleep(3);shot('confirm');print(ui());tap('Delete &amp; reset','Delete','Clear &amp; reset',tries=2);time.sleep(3);print(ui())
sh('shell','am','force-stop',C);sh('install','android/teukbo-console.apk');launch('C초기화후')
print('  시험',ev(TEST));time.sleep(6);notes()
ev("(async()=>{const s=await getSub();if(s)await post('/api/unsub',{endpoint:s.endpoint})})()")
