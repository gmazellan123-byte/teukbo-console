set -x
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo; U=https://teukbo-console.gmazellan123.workers.dev
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
curl -sL -o /tmp/dl.apk $U/app.apk; { sha256sum /tmp/dl.apk android/teukbo-console.apk; curl -s $U/.well-known/assetlinks.json; echo; } > $O/info.txt
adb install -r /tmp/dl.apk > $O/install.txt 2>&1
adb shell pm grant $P android.permission.POST_NOTIFICATIONS
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION; do adb shell pm grant com.android.chrome android.permission.$p; done
adb shell settings put secure immersive_mode_confirmations confirmed
adb emu geo fix 127.11 36.99
adb shell dumpsys package com.android.chrome | grep versionName | head -1 >> $O/info.txt
adb shell am start -W -n $P/.Main; sleep 45; adb exec-out screencap -p > $O/1.png
adb forward tcp:9222 localabstract:chrome_devtools_remote; pip install -q websocket-client
python3 - >> $O/info.txt 2>&1 <<'PY'
import json,urllib.request,websocket
t=[x for x in json.load(urllib.request.urlopen('http://127.0.0.1:9222/json')) if 'teukbo' in x['url']][0]
w=websocket.create_connection(t['webSocketDebuggerUrl'],suppress_origin=True)
def ev(e):
    w.send(json.dumps({'id':1,'method':'Runtime.evaluate','params':{'expression':e,'awaitPromise':True,'returnByValue':True}}))
    while True:
        r=json.loads(w.recv())
        if r.get('id')==1:return r['result']
print(ev("JSON.stringify({ua:navigator.userAgent,fs:matchMedia('(display-mode:fullscreen)').matches,inner:[innerWidth,innerHeight],screen:[screen.width,screen.height],still:still.matches,W,H,off:!!off,HP,sky:$('sky').innerText,notif:Notification.permission,count:(()=>{const x=cx.getImageData(0,0,cv.width,cv.height).data;let n=0;for(let i=3;i<x.length;i+=4)n+=x[i]>0;return n})()})"))
PY
sleep 2; adb exec-out screencap -p > $O/2.png
exit 0
