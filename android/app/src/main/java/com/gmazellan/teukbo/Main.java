package com.gmazellan.teukbo;

import android.Manifest;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import androidx.browser.trusted.TrustedWebActivityDisplayMode;
import com.google.androidbrowserhelper.trusted.LauncherActivity;
import com.google.androidbrowserhelper.trusted.TwaLauncher;

/** EHS 특보경보 웹앱을 크롬 엔진으로 전체화면에 띄웁니다. */
public class Main extends LauncherActivity {
    private static final String CHROME = "com.android.chrome";

    /** 안드로이드 13부터는 앱 자체의 알림 허용이 있어야 크롬이 알림 등록을 유지합니다. */
    private boolean needAsk() {
        return Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED;
    }

    @Override
    protected boolean shouldLaunchImmediately() { return !needAsk(); }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Notify.channel(this);
        if (needAsk() && !isFinishing() && state == null) requestPermissions(new String[] {Manifest.permission.POST_NOTIFICATIONS}, 1);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] names, int[] results) {
        super.onRequestPermissionsResult(code, names, results);
        if (!isFinishing()) launchTwa();
    }

    /** 기본 브라우저가 달라도 알림 등록이 한곳에 유지되도록 크롬을 먼저 씁니다. */
    @Override
    protected TwaLauncher createTwaLauncher() {
        try {
            if (getPackageManager().getApplicationInfo(CHROME, 0).enabled) return new TwaLauncher(this, CHROME);
        } catch (PackageManager.NameNotFoundException e) { /* 크롬이 없으면 기본 방식 */ }
        return super.createTwaLauncher();
    }

    @Override
    protected TrustedWebActivityDisplayMode getDisplayMode() {
        // 상태표시줄·탐색 막대를 숨기고 카메라 구멍 옆까지 화면을 채웁니다(1 = SHORT_EDGES).
        return new TrustedWebActivityDisplayMode.ImmersiveMode(true, 1);
    }
}
