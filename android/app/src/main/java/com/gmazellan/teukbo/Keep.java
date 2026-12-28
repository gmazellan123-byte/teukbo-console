package com.gmazellan.teukbo;

import android.app.job.JobParameters;
import android.app.job.JobService;

/** 알람 예약이 끊겼을 때를 대비한 15분 간격 예비 확인. */
public class Keep extends JobService {
    @Override
    public boolean onStartJob(final JobParameters p) {
        Watch.start(getApplicationContext());
        new Thread(() -> { Watch.check(getApplicationContext(), -1); jobFinished(p, false); }).start();
        return true;
    }

    @Override
    public boolean onStopJob(JobParameters p) { return false; }
}
