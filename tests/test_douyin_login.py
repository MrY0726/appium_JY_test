from __future__ import annotations

import pytest

from pages.jianying_login import LoginProfilePage
from pages.jianying_privacy_pages import HomePage
from utils.config_loader import load_config


def _get_douyin_credentials(config_path: str) -> tuple[str, str]:
    cfg = load_config(config_path)
    douyin_cfg = cfg.raw.get("login", {}).get("douyin", {})
    username = str(douyin_cfg.get("username") or "").strip()
    password = str(douyin_cfg.get("password") or "").strip()

    assert username, "配置文件中未设置 login.douyin.username"
    assert password, "配置文件中未设置 login.douyin.password"
    return username, password


@pytest.mark.e2e
def test_login_by_douyin_password(driver, request):
    """验证通过抖音第三方密码登录剪映。"""

    step_screenshot = getattr(request.node, "step_screenshot", False)
    config_path = request.config.getoption("--config")
    username, password = _get_douyin_credentials(config_path)

    home_page = HomePage(driver, step_screenshot=step_screenshot)
    home_page.assert_loaded()

    profile_page = home_page.go_to_login_profile()
    profile_page.assert_loaded()
    assert isinstance(profile_page, LoginProfilePage)

    authorize_page = profile_page.open_login_if_needed()
    if authorize_page is None:
        profile_page.assert_logged_in()
        return

    authorize_page.assert_loaded()
    douyin_login_page = authorize_page.continue_with_douyin()
    douyin_login_page.login_with_password(username, password)

    home_page.dismiss_known_popups(context='抖音登录提交后')
    home_page.find_visible(HomePage.HOT_TEXT, timeout=10)
    profile_page = home_page.go_to_login_profile()
    profile_page.assert_loaded()
    profile_page.assert_logged_in()
