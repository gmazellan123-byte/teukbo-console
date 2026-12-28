package com.gmazellan.teukbo;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;

/** 화면의 [알림 받기]에서 부르는 창: 앱 알림을 허용받고, 앱을 새로 띄워 크롬에 바로 반영합니다. */
public class Ask extends Activity {
    private boolean away;

    private boolean on() {
        return Build.VERSION.SDK_INT < 24 || ((NotificationManager) getSystemService(NOTIFICATION_SERVICE)).areNotificationsEnabled();
    }

    /** 열 앱은 고정입니다. 설치돼 있지 않으면 Play 스토어의 해당 화면을 엽니다. */
    static final String OMNI = "com.douzone.bizbox.klago.app.erp10";
    private void omni() {
        try {
            Intent i = getPackageManager().getLaunchIntentForPackage(OMNI);
            if (i == null) i = new Intent(Intent.ACTION_VIEW, Uri.parse("https://play.google.com/store/apps/details?id=" + OMNI));
            startActivity(i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (Exception e) {
            android.widget.Toast.makeText(this, "OmniEsol 앱을 열지 못했습니다", android.widget.Toast.LENGTH_LONG).show();
        }
    }

    private void done() {
        if (on()) startActivity(new Intent(this, Main.class).setAction(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK));
        finish();
    }

    /** 허용 창이 더는 뜨지 않는 경우 이 앱의 알림 설정을 엽니다. */
    private void settings() {
        away = true;
        Intent i = Build.VERSION.SDK_INT >= 26
            ? new Intent(Settings.ACTION_APP_NOTIFICATION_SETTINGS).putExtra(Settings.EXTRA_APP_PACKAGE, getPackageName())
            : new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", getPackageName(), null));
        startActivity(i);
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Notify.channel(this);
        Uri u = getIntent().getData();
        if (u != null && "kick".equals(u.getHost())) {   /* 시험 알림: 번호만 받고 문구는 서버에서 가져옵니다 */
            int t = -1;
            try { t = Integer.parseInt(u.getQueryParameter("t")); } catch (Exception e) { /* 번호가 없으면 실제 확인 */ }
            if ("1".equals(u.getQueryParameter("s"))) Watch.after(this, 5000, Math.max(t, 0)); else Watch.now(this, t);
            finish();
            return;
        }
        if (u != null && "omni".equals(u.getHost())) { omni(); finish(); return; }   /* 안내문을 붙여넣을 OmniEsol 열기 */
        if (state != null) { away = state.getBoolean("away"); return; }
        if (on()) done();
        else if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) requestPermissions(new String[] {Manifest.permission.POST_NOTIFICATIONS}, 1);
        else settings();
    }

    @Override
    protected void onSaveInstanceState(Bundle b) { super.onSaveInstanceState(b); b.putBoolean("away", away); }

    @Override
    public void onRequestPermissionsResult(int code, String[] names, int[] results) {
        if (results.length == 0) return;
        if (on() || (Build.VERSION.SDK_INT >= 23 && shouldShowRequestPermissionRationale(Manifest.permission.POST_NOTIFICATIONS))) done();
        else settings();
    }

    private boolean left;
    @Override
    protected void onStop() { super.onStop(); if (away) left = true; }
    @Override
    protected void onResume() { super.onResume(); if (away && left) done(); }
}
