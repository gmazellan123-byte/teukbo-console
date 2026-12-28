# 가상 기기에서 알림이 켜진 채 유지되고 닫힌 상태에서도 오는지 확인합니다
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
curl -sL -o /tmp/old.apk https://raw.githubusercontent.com/gmazellan123-byte/teukbo-console/ab48374/android/teukbo-console.apk; adb install /tmp/old.apk
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant com.android.chrome android.permission.$p; done
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell cmd connectivity airplane-mode disable; adb shell svc wifi enable; adb shell svc data enable
for i in $(seq 1 30); do adb shell ping -c1 -W2 teukbo-console.gmazellan123.workers.dev >/dev/null 2>&1 && break; [ $i = 12 ] && { adb shell svc wifi disable; sleep 3; adb shell svc wifi enable; }; sleep 3; done; echo "net $i"
sleep 40; adb shell settings put global hide_error_dialogs 1
pip install -q websocket-client; adb logcat -c
timeout 600 python3 android/e2e.py > $O/info.txt 2>&1
adb logcat -d | grep -iE "teukbo|TWA|TrustedWeb|gcm|fcm|PushMess|cr_Notif|cr_Perm|FATAL" | tail -80 > $O/log.txt
exit 0
