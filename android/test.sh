# 업데이트 뒤 화면 채움과 알림 유지를 확인합니다
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
curl -sL -o /tmp/old.apk https://raw.githubusercontent.com/gmazellan123-byte/teukbo-console/3bc8d71/android/teukbo-console.apk; adb install /tmp/old.apk
adb shell wm size 1080x2520; adb shell wm density 480; adb shell cmd overlay enable-exclusive --category com.android.internal.display.cutout.emulation.hole
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant com.android.chrome android.permission.$p; done
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell settings put global hide_error_dialogs 1
for i in $(seq 1 30); do adb shell ping -c1 -W2 teukbo-console.gmazellan123.workers.dev >/dev/null 2>&1 && break; sleep 3; done; sleep 25
pip install -q websocket-client pillow
timeout 600 python3 android/e2e.py > $O/info.txt 2>&1
exit 0
