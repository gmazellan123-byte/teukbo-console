set -x
mkdir -p /tmp/out; O=/tmp/out; P=com.gmazellan.teukbo
adb root; sleep 3; adb wait-for-device
adb shell 'echo "chrome --no-first-run --disable-fre --no-default-browser-check" > /data/local/tmp/chrome-command-line'; adb shell am set-debug-app --persistent com.android.chrome
adb install -r android/teukbo-console.apk > $O/install.txt 2>&1
adb shell pm grant $P android.permission.POST_NOTIFICATIONS
adb shell settings put secure immersive_mode_confirmations confirmed
adb shell dumpsys package com.android.chrome | grep versionName | head -1 > $O/info.txt
adb logcat -c; adb shell am start -W -n $P/.Main >> $O/info.txt 2>&1
sleep 40; adb exec-out screencap -p > $O/1.png
adb shell dumpsys activity activities | grep -E "ResumedActivity|topResumed" | head -3 >> $O/info.txt
adb shell pm get-app-links $P >> $O/info.txt
adb shell am force-stop $P; adb shell input keyevent HOME; sleep 2; adb shell am start -W -n $P/.Main; sleep 15; adb exec-out screencap -p > $O/2.png
adb logcat -d | grep -iE "teukbo|TWALauncher|digital|asset|FATAL" | tail -40 > $O/log.txt
exit 0
