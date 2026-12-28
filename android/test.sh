# 가상 기기에서 설치·업데이트·실행을 확인합니다
set -x
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo; U=https://teukbo-console.gmazellan123.workers.dev
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
curl -sL -o /tmp/old.apk https://raw.githubusercontent.com/gmazellan123-byte/teukbo-console/c0503a0/android/teukbo-console.apk
{ echo old; adb install /tmp/old.apk; adb shell dumpsys package $P | grep versionName; echo update; adb install -r android/teukbo-console.apk; adb shell dumpsys package $P | grep versionName; } > $O/info.txt 2>&1
adb shell pm grant $P android.permission.POST_NOTIFICATIONS
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION; do adb shell pm grant com.android.chrome android.permission.$p; done
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell input keyevent HOME; sleep 6; adb shell input swipe 540 1900 540 500 300; sleep 6; adb exec-out screencap -p > $O/1.png
adb shell am start -W -n $P/.Main; sleep 2; adb exec-out screencap -p > $O/0.png; sleep 40; adb exec-out screencap -p > $O/2.png
adb shell pm get-app-links $P >> $O/info.txt
exit 0
