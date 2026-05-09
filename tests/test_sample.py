from __future__ import annotations

import pytest


@pytest.mark.e2e
def test_app_launch_smoke(driver):
    """最小可运行示例：只验证 session 建立成功，并打印基础信息。

    只要你的 Appium Server、设备/模拟器、以及配置正确，这个用例就能跑通。
    """
    assert driver.session_id is not None

    caps = driver.capabilities or {}
    # 断言一些关键字段存在（不同环境字段略有差异，这里做宽松检查）
    assert "platformName" in caps or "platform" in caps
