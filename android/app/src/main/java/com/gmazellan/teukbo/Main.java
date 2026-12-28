package com.gmazellan.teukbo;

import androidx.browser.trusted.TrustedWebActivityDisplayMode;
import com.google.androidbrowserhelper.trusted.LauncherActivity;

/** EHS 특보경보 웹앱을 크롬 엔진으로 전체화면에 띄웁니다. */
public class Main extends LauncherActivity {
    @Override
    protected TrustedWebActivityDisplayMode getDisplayMode() {
        // 상태표시줄·탐색 막대를 숨기고 카메라 구멍 옆까지 화면을 채웁니다(1 = SHORT_EDGES).
        return new TrustedWebActivityDisplayMode.ImmersiveMode(true, 1);
    }
}
