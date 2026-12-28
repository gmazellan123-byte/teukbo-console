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
print(sh('shell','dumpsys','package','com.android.chrome').split('versionName=')[1][:20])
start();time.sleep(35);tap('Allow','While using the app','Allow this time');time.sleep(3)
TEST="(async()=>{$('test').click();await new Promise(r=>setTimeout(r,3500));const a=$('test').textContent;await new Promise(r=>setTimeout(r,3500));return a+' / '+$('pushst').textContent})()"
print('A1 이전 버전 처음',ev(STATE))
ev("go('menu');$('push').click()");time.sleep(7);tap('Allow','허용');time.sleep(12)
print('A2 켠 뒤',ev(STATE));sh('shell','pm','revoke',P,'android.permission.POST_NOTIFICATIONS');sh('shell','pm','clear-permission-flags',P,'android.permission.POST_NOTIFICATIONS','user-set','user-fixed');time.sleep(2)
print('A3 시험',ev(TEST));time.sleep(6);notes();print('A4 풀림 확인',ev(STATE))
sh('shell','input','keyevent','HOME')
print('업데이트',sh('install','-r','android/teukbo-console.apk').strip()[-7:])
start();time.sleep(8);print('B1 업데이트 직후',ev(STATE))
print('  참조',ev("document.referrer+' '+twa()"));
ev("go('menu')");time.sleep(1);x=ev("(()=>{const r=$('push').getBoundingClientRect(),q=devicePixelRatio;return [Math.round((r.x+r.width/2)*q),Math.round((r.y+r.height/2)*q)]})()");sh('shell','input','tap',str(x[0]),str(x[1]));time.sleep(4);shot('ask');tap('Allow','허용');time.sleep(20)
print('2 스위치 누르고 허용한 뒤',ev(STATE));shot('home');ev("go('menu')");time.sleep(1);shot('on')
print('3 시험',ev(TEST));time.sleep(4);shot('test');time.sleep(4);notes()
sh('shell','input','keyevent','HOME');time.sleep(2);sh('shell','am','force-stop',P);time.sleep(3);start();time.sleep(12)
print('  버전',re.findall(r'versionName=\S+',sh('shell','dumpsys','package',P)),re.findall(r'POST_NOTIFICATIONS: granted=\w+',sh('shell','dumpsys','package',P)));print('4 다시 열기',ev(STATE));shot('reopen')
sh('shell','input','keyevent','HOME');time.sleep(2);sh('shell','am','kill','com.android.chrome');sh('shell','am','force-stop',P);time.sleep(3);start();time.sleep(15)
print('5 크롬까지 내린 뒤',ev(STATE))
print('6 5초 뒤 시험',ev("(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();if(!s)return 'none';const r=await fetch('/api/test',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:s.endpoint,sample:{i:0,title:'한파경보 발표',body:'시험'}})});return r.status+' '+await r.text()})()"))
sh('shell','input','keyevent','HOME');sh('shell','am','force-stop',P);sh('shell','am','kill','com.android.chrome');sh('shell','input','keyevent','SLEEP');time.sleep(25);print('  크롬 프로세스:',repr(sh('shell','pidof','com.android.chrome')));notes()
sh('shell','input','keyevent','WAKEUP');time.sleep(2);shot('lock');sh('shell','wm','dismiss-keyguard');sh('shell','cmd','statusbar','expand-notifications');time.sleep(3);shot('panel');sh('shell','cmd','statusbar','collapse')
start();time.sleep(12);print('7 정리',ev("(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();if(!s)return 'none';await fetch('/api/unsub',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:s.endpoint})});return 'ok'})()"))
print('--- 새 휴대폰에 처음 설치')
sh('uninstall',P);sh('shell','pm','clear','com.android.chrome');
for p in ('ACCESS_FINE_LOCATION','ACCESS_COARSE_LOCATION','POST_NOTIFICATIONS'):sh('shell','pm','grant','com.android.chrome','android.permission.'+p)
sh('install','android/teukbo-console.apk');start();time.sleep(5);shot('first');tap('Allow','허용');time.sleep(30);tap('Allow');time.sleep(8)
print('N1',ev(STATE));shot('first2');print('N2 시험',ev(TEST));time.sleep(5);notes()
ev("(async()=>{const s=await(await navigator.serviceWorker.ready).pushManager.getSubscription();if(s)await fetch('/api/unsub',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({endpoint:s.endpoint})})})()")
