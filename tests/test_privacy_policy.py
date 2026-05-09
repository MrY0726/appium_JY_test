from __future__ import annotations

import pytest

from pages.jianying_privacy_pages import HomePage


@pytest.mark.e2e
def test_open_privacy_policy_from_profile(driver, request):
    """验证从首页进入隐私政策页面。"""

    step_screenshot = getattr(request.node, "step_screenshot", False)

    home_page = HomePage(driver, step_screenshot=step_screenshot)
    home_page.assert_loaded()

    profile_page = home_page.go_to_profile()
    profile_page.assert_loaded()

    more_menu_page = profile_page.open_more_menu()
    more_menu_page.assert_loaded()

    privacy_policy_page = more_menu_page.open_privacy_policy()
    privacy_policy_page.assert_loaded()
