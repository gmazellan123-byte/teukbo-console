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
print('sdk',sh('shell','getprop','ro.build.version.sdk').strip(),'chrome',sh('shell','dumpsys','package','com.android.chrome').split('versionName=')[1][:14])
start();time.sleep(8);tap('Allow','허용',tries=2);time.sleep(22);tap('Allow while visiting the site','Allow');time.sleep(8)
print('1 이전 1.3',ev(STATE));look('old')
sh('shell','input','keyevent','HOME');print('업데이트',sh('install','-r','android/teukbo-console.apk').strip()[-7:]);start();time.sleep(15)
print('2 업데이트 직후',ev(STATE));look('new')
sh('shell','am','force-stop',P);sh('shell','am','force-stop','com.android.chrome');time.sleep(2);start();time.sleep(16)
print('3 완전히 닫았다 열기',re.findall(r'versionName=\S+',sh('shell','dumpsys','package',P)),ev(STATE));look('home')
for t in ('cal','menu'):ev("go('"+t+"')");time.sleep(1);look(t)
ev("$('nNew').click()");time.sleep(1);look('cmp')
print('4 시험 알림',ev("go('menu')"),ev(TEST));time.sleep(5);notes()
print('5 5초 뒤',ev("(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();if(!s)return 'none';const r=await fetch('/api/test',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:s.endpoint,sample:{i:0,title:'한파경보 발표',body:'시험'}})});return r.status})()"))
sh('shell','input','keyevent','HOME');sh('shell','am','force-stop',P);sh('shell','am','kill','com.android.chrome');sh('shell','input','keyevent','SLEEP');time.sleep(25);notes();sh('shell','input','keyevent','WAKEUP');sh('shell','wm','dismiss-keyguard')
start();time.sleep(12);ev("(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();if(s)await fetch('/api/unsub',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:s.endpoint})})})()")
