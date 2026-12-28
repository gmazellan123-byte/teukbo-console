# 여러 방법으로 앱을 열었을 때 아래 메뉴가 늘 보이는지 확인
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
    top=sh('shell','dumpsys','window','|','grep','-m1','statusBars');bar=43 if isinstance(x,list) and x[3]>20 else 0
    if not isinstance(x,list):print('  화면 연결 안 됨',x);crash();return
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
def pref(k):
    m=re.search(r'name="'+k+r'"[^>]*?(?:value="([^"]*)"|>([^<]*)<)',sh('shell','cat','/data/data/'+P+'/shared_prefs/watch.xml'));return (m.group(1) or m.group(2)) if m else None
NAT="JSON.stringify({perm:Notification.permission,nat:!!nat(),allow:allow(),subbed,checked:$('push').checked,msg:$('pushst').textContent,test:$('test').textContent,tab})"

M="""(()=>{const e=document.createElement('i');document.body.append(e);const g=c=>{e.style.cssText='position:fixed;visibility:hidden;'+c;return e.getBoundingClientRect()};const r={ih:innerHeight,oh:outerHeight,sh:screen.height,ah:screen.availHeight,vv:Math.round(visualViewport.height),ch:document.documentElement.clientHeight,dvh:g('height:100dvh').height,svh:g('height:100svh').height,lvh:g('height:100lvh').height,st:g('height:env(safe-area-inset-top)').height,sb:g('height:env(safe-area-inset-bottom)').height,smb:g('height:env(safe-area-max-inset-bottom,0px)').height,pb:getComputedStyle(document.documentElement).getPropertyValue('--pb'),nav:[Math.round($('nav').getBoundingClientRect().top),Math.round($('nav').getBoundingClientRect().bottom)],tab};e.remove();return JSON.stringify(r)})()"""
def url(u):sh('shell','am','start','-W','-a','android.intent.action.VIEW','-d',"'"+U+u+"'",'-n',P+'/.Main')
def m(k,s=True):
    print(k,ev(M))
    if s:shot(k)
sh('shell','pm','grant',P,'android.permission.POST_NOTIFICATIONS')
start();time.sleep(20);tap('Allow while visiting the site','No thanks','Use without an account',tries=2);time.sleep(6);m('a_first')
for r in range(3):
    url('?t=0');time.sleep(10);m('b_front%d'%r,r==0)
    sh('shell','input','keyevent','HOME');time.sleep(2);url('?t=0');time.sleep(10);m('c_back%d'%r,r==0)
    sh('shell','input','keyevent','HOME');time.sleep(2);sh('shell','am','kill',C);sh('shell','am','kill',P);time.sleep(2);url('?t=0');time.sleep(12);m('d_killed%d'%r,r==0)
    sh('shell','am','force-stop',C);sh('shell','am','force-stop',P);time.sleep(2);url('?t=0');time.sleep(14);m('e_stopped%d'%r,r==0)
    sh('shell','input','keyevent','HOME');time.sleep(2);sh('shell','input','keyevent','SLEEP');time.sleep(3);sh('shell','input','keyevent','WAKEUP');sh('shell','wm','dismiss-keyguard');sh('shell','cmd','statusbar','expand-notifications');time.sleep(2);url('?t=0');sh('shell','cmd','statusbar','collapse');time.sleep(10);m('f_panel%d'%r,r==0)
    sh('shell','input','keyevent','HOME');time.sleep(2);start();time.sleep(8);m('g_icon%d'%r,r==0)
    sh('shell','am','force-stop',C);sh('shell','am','force-stop',P);time.sleep(2);start();time.sleep(14);m('h_iconcold%d'%r,r==0)
sh('shell','cmd','overlay','enable-exclusive','--category','com.android.internal.systemui.navbar.gestural');time.sleep(4)
sh('shell','am','force-stop',C);sh('shell','am','force-stop',P);time.sleep(2);start();time.sleep(14);m('i_gesture');url('?t=0');time.sleep(10);m('j_gesture_note')
