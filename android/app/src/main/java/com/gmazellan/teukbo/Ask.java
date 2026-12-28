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
