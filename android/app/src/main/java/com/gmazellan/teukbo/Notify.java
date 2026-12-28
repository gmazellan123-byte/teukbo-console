package com.gmazellan.teukbo;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.content.Context;
import android.os.Build;
import androidx.annotation.NonNull;
import com.google.androidbrowserhelper.trusted.DelegationService;

/** 크롬이 받은 특보 알림을 앱 이름으로, 화면 위에 뜨는 중요 알림으로 보여 줍니다. */
public class Notify extends DelegationService {
    private static final String ID = "teukbo";

    static NotificationManager channel(Context c) {
        NotificationManager m = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26 && m.getNotificationChannel(ID) == null) {
            NotificationChannel ch = new NotificationChannel(ID, "기상특보 알림", NotificationManager.IMPORTANCE_HIGH);
            ch.enableVibration(true);
            ch.setVibrationPattern(new long[] {0, 400, 150, 400, 150, 800});
            ch.setLockscreenVisibility(Notification.VISIBILITY_PUBLIC);
            m.createNotificationChannel(ch);
        }
        return m;
    }

    private static boolean on(NotificationManager m) {
        if (Build.VERSION.SDK_INT < 24) return true;
        if (!m.areNotificationsEnabled()) return false;
        return Build.VERSION.SDK_INT < 26 || m.getNotificationChannel(ID).getImportance() != NotificationManager.IMPORTANCE_NONE;
    }

    @Override
    public boolean onAreNotificationsEnabled(@NonNull String name) { return on(channel(this)); }

    @Override
    public boolean onNotifyNotificationWithChannel(@NonNull String tag, int id, @NonNull Notification n, @NonNull String name) {
        NotificationManager m = channel(this);
        if (!on(m)) return false;
        if (Build.VERSION.SDK_INT >= 26) n = Notification.Builder.recoverBuilder(this, n).setChannelId(ID).build();
        m.notify(tag, id, n);
        return true;
    }
}
