package com.gmazellan.teukbo;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.job.JobInfo;
import android.app.job.JobScheduler;
import android.content.BroadcastReceiver;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.graphics.BitmapFactory;
import android.net.Uri;
import android.os.Build;
import android.os.SystemClock;
import android.util.Base64;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.SecureRandom;
import org.json.JSONArray;
import org.json.JSONObject;

/** 5분마다 서버에 새 특보가 있는지 직접 물어보고 알림을 띄웁니다. 크롬의 알림 허용과 무관합니다. */
public class Watch extends BroadcastReceiver {
    static final String HOME = "https://teukbo-console.gmazellan123.workers.dev";
    /* 안드로이드가 예약을 조금씩 늦추므로 4분으로 걸어 실제로는 약 5분 간격이 되게 합니다 */
    private static final long EVERY = 4 * 60_000L;
    private static final Object LOCK = new Object();

    static SharedPreferences prefs(Context c) { return c.getSharedPreferences("watch", Context.MODE_PRIVATE); }

    /** 이 휴대폰의 임의 번호. 개인정보가 아니며, 지역·알림 설정을 서버에서 찾는 데만 씁니다. */
    static synchronized String id(Context c) {
        String d = prefs(c).getString("id", null);
        if (d == null) {
            byte[] b = new byte[18];
            new SecureRandom().nextBytes(b);
            d = Base64.encodeToString(b, Base64.URL_SAFE | Base64.NO_WRAP | Base64.NO_PADDING);
            prefs(c).edit().putString("id", d).apply();
        }
        return d;
    }

    private static PendingIntent tick(Context c, int t) {
        int f = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0);
        return PendingIntent.getBroadcast(c, t < 0 ? 0 : 1, new Intent(c, Watch.class).putExtra("t", t), f);
    }

    /** t: 시험 알림 번호(-1이면 실제 특보 확인) */
    static void after(Context c, long ms, int t) {
        AlarmManager m = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        long at = SystemClock.elapsedRealtime() + ms;
        if (Build.VERSION.SDK_INT >= 23) m.setAndAllowWhileIdle(AlarmManager.ELAPSED_REALTIME_WAKEUP, at, tick(c, t));
        else m.set(AlarmManager.ELAPSED_REALTIME_WAKEUP, at, tick(c, t));
    }

    /** 예약이 끊기지 않게 15분 간격의 예비 확인도 걸어 둡니다. 재부팅 뒤에도 유지됩니다. */
    static void start(Context c) {
        after(c, EVERY, -1);
        try { job(c); } catch (RuntimeException e) { android.util.Log.w("teukbo", "예비 확인을 걸지 못함", e); }
    }

    private static void job(Context c) {
        JobScheduler j = (JobScheduler) c.getSystemService(Context.JOB_SCHEDULER_SERVICE);
        boolean has = false;
        for (JobInfo i : j.getAllPendingJobs()) if (i.getId() == 1) has = true;
        if (!has) j.schedule(new JobInfo.Builder(1, new ComponentName(c, Keep.class)).setPeriodic(15 * 60_000L).setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY).setPersisted(true).build());
    }

    static void now(Context c, int t) { c.sendBroadcast(new Intent(c, Watch.class).putExtra("t", t).addFlags(Intent.FLAG_RECEIVER_FOREGROUND)); }

    @Override
    public void onReceive(final Context c, Intent in) {
        final int t = in.getIntExtra("t", -1);
        final PendingResult r = goAsync();
        final Context app = c.getApplicationContext();
        if (t < 0) start(app);
        new Thread(() -> { try { check(app, t); } finally { r.finish(); } }).start();
    }

    static boolean check(Context c, int t) {
        synchronized (LOCK) {
            HttpURLConnection h = null;
            try {
                SharedPreferences p = prefs(c);
                String q = "/api/poll?d=" + id(c) + "&a=" + p.getLong("a", 0) + (t >= 0 ? "&t=" + t : "");
                h = (HttpURLConnection) new URL(HOME + q).openConnection();
                h.setConnectTimeout(4000); h.setReadTimeout(5000); h.setUseCaches(false);
                if (h.getResponseCode() != 200) return false;
                ByteArrayOutputStream o = new ByteArrayOutputStream();
                byte[] b = new byte[4096]; int n;
                try (InputStream s = h.getInputStream()) { while ((n = s.read(b)) > 0 && o.size() < 65536) o.write(b, 0, n); }
                JSONObject j = new JSONObject(o.toString("UTF-8")), m = j.optJSONObject("m");
                if (t < 0 && j.has("a")) p.edit().putLong("a", Math.max(p.getLong("a", 0), j.getLong("a"))).putLong("last", System.currentTimeMillis()).apply();
                if (m != null) show(c, m);
                return true;
            } catch (Exception e) { return false; } finally { if (h != null) h.disconnect(); }
        }
    }

    /** 크롬을 통해 먼저 도착한 같은 특보는 다시 울리지 않습니다. */
    static synchronized boolean seen(Context c, JSONArray ids) {
        String was = prefs(c).getString("seen", "");
        boolean dup = ids.length() == 0 || was.contains(ids.optString(0) + ";");
        StringBuilder s = new StringBuilder(was);
        for (int i = 0; i < ids.length(); i++) s.append(ids.optString(i)).append(';');
        keep(c, s.toString());
        return dup;
    }

    /** 크롬이 넘긴 태그는 끝부분이 특보 번호입니다. */
    static synchronized boolean seenTag(Context c, String tag) {
        String was = prefs(c).getString("seen", "");
        for (String k : was.split(";")) if (k.length() > 8 && tag.endsWith(k)) return true;
        keep(c, was + (tag.length() > 24 ? tag.substring(tag.length() - 24) : tag) + ";");
        return false;
    }

    private static void keep(Context c, String v) {
        prefs(c).edit().putString("seen", v.length() > 3000 ? v.substring(v.length() - 2000) : v).apply();
    }

    private static void show(Context c, JSONObject m) {
        JSONArray ids = m.optJSONArray("ids");
        if (ids == null || seen(c, ids)) return;
        NotificationManager nm = Notify.channel(c);
        String title = m.optString("title"), body = m.optString("body"), url = m.optString("url", "/");
        if (!url.startsWith("/")) url = "/";
        int f = PendingIntent.FLAG_UPDATE_CURRENT | (Build.VERSION.SDK_INT >= 23 ? PendingIntent.FLAG_IMMUTABLE : 0), key = url.equals("/") || url.startsWith("/?t=") ? 1 : ids.optString(0).hashCode();
        PendingIntent open = PendingIntent.getActivity(c, key, new Intent(c, Main.class).setAction(Intent.ACTION_VIEW).setData(Uri.parse(HOME + url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), f);
        Notification.Builder b = Build.VERSION.SDK_INT >= 26 ? new Notification.Builder(c, Notify.ID) : new Notification.Builder(c).setPriority(Notification.PRIORITY_HIGH).setDefaults(Notification.DEFAULT_ALL);
        b.setSmallIcon(R.drawable.ic_note).setLargeIcon(BitmapFactory.decodeResource(c.getResources(), R.drawable.splash)).setColor(0xFF122F6B)
            .setContentTitle(title).setContentText(body.split("\n")[0]).setStyle(new Notification.BigTextStyle().bigText(body))
            .setContentIntent(open).setAutoCancel(true).setShowWhen(true).setVisibility(Notification.VISIBILITY_PUBLIC);
        nm.notify("watch", key, b.build());
    }
}
