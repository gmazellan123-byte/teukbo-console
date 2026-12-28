package com.gmazellan.teukbo;

import android.Manifest;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import androidx.browser.trusted.TrustedWebActivityDisplayMode;
import com.google.androidbrowserhelper.trusted.LauncherActivity;
import com.google.androidbrowserhelper.trusted.TwaLauncher;

/** EHS 특보경보 웹앱을 크롬 엔진으로 주소창 없이 띄웁니다. */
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
        Watch.start(this);
        Watch.now(this, -1);
        if (needAsk() && !isFinishing() && state == null) requestPermissions(new String[] {Manifest.permission.POST_NOTIFICATIONS}, 1);
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] names, int[] results) {
        super.onRequestPermissionsResult(code, names, results);
        if (!isFinishing()) launchTwa();
    }

    /** 화면이 이 휴대폰의 번호와 앱 알림 허용 여부를 알 수 있게 주소에 붙입니다. */
    @Override
    protected Uri getLaunchingUrl() {
        return super.getLaunchingUrl().buildUpon().appendQueryParameter("d", Watch.id(this)).appendQueryParameter("v", "7").appendQueryParameter("n", Notify.on(Notify.channel(this)) ? "1" : "0")
            .appendQueryParameter("l", String.valueOf(Watch.prefs(this).getLong("last", 0))).build();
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
        // 완전 전체화면은 일부 휴대폰에서 카메라 줄이 회색으로 비어, 상태표시줄을 남색으로 채우는 방식을 씁니다.
        return new TrustedWebActivityDisplayMode.DefaultMode();
    }
}
