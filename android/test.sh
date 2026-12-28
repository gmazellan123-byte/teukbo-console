# 안내문 복사 뒤 OmniEsol 앱이 열리는지 확인합니다
# 1.6 확인
# 새 화면이 배포된 뒤 시작
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
adb install android/teukbo-console.apk
# OmniEsol과 이름이 같은 빈 앱을 대신 깔아 둡니다
mkdir -p /tmp/stub; cat > /tmp/stub/AndroidManifest.xml <<'M'
<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.douzone.bizbox.klago.app.erp10"><application android:label="OmniEsol" android:hasCode="false"><activity android:name="android.app.Activity" android:label="OmniEsol" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>
M
S=${ANDROID_HOME:-$ANDROID_SDK_ROOT}; B=$(ls -d $S/build-tools/* | sort -V | tail -1); J=$(ls -d $S/platforms/android-3*/android.jar | sort -V | head -1)
( cd /tmp/stub && $B/aapt2 link --manifest AndroidManifest.xml -I $J -o u.apk --min-sdk-version 24 --target-sdk-version 35 && $B/zipalign -f 4 u.apk a.apk && keytool -genkeypair -keystore d.jks -storepass android -keypass android -alias d -keyalg RSA -dname CN=d -validity 100 && $B/apksigner sign --ks d.jks --ks-pass pass:android a.apk && adb install a.apk ) > $O/stub.txt 2>&1
adb shell wm size 1080x2520; adb shell wm density 480; adb shell cmd overlay enable-exclusive --category com.android.internal.display.cutout.emulation.hole
for p in ACCESS_FINE_LOCATION ACCESS_COARSE_LOCATION POST_NOTIFICATIONS; do adb shell pm grant com.android.chrome android.permission.$p; done
adb shell settings put secure immersive_mode_confirmations confirmed; adb shell settings put global hide_error_dialogs 1
for i in $(seq 1 30); do adb shell ping -c1 -W2 teukbo-console.gmazellan123.workers.dev >/dev/null 2>&1 && break; sleep 3; done; sleep 25
pip install -q websocket-client pillow
timeout 1080 python3 android/omni.py > $O/info.txt 2>&1
exit 0
