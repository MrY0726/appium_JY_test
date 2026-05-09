from __future__ import annotations

from appium.webdriver.common.appiumby import AppiumBy

from pages.base_page import BasePage


# ==================== Home Page ====================
class HomePage(BasePage):
    """剪映首页及隐私政策相关页面对象集合。"""

    HOT_TEXT = (
        AppiumBy.XPATH,
        '//*[@text="热门"]',
    )
    RECOMMEND_TEXT = (
        AppiumBy.XPATH,
        '//*[@text="推荐"]',
    )
    ALL_TEXT = (
        AppiumBy.XPATH,
        '//*[@text="全部"]',
    )
    MINE_TAB = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.lemon.lv:id/tab_name").text("我的")',
    )

    def assert_loaded(self) -> None:
        self.assert_exists(self.HOT_TEXT, step='校验首页显示"热门"')
        if self.exists(self.RECOMMEND_TEXT, timeout=5):
            self.assert_exists(self.RECOMMEND_TEXT, step='校验首页显示"推荐"')
            return

        self.assert_exists(self.ALL_TEXT, step='校验首页显示"全部"')

    def go_to_profile(self) -> "ProfilePage":
        self.click(self.MINE_TAB, step='点击"我的"进入个人界面')
        profile_page = ProfilePage(self.driver, step_screenshot=self._step_screenshot)
        profile_page.dismiss_known_popups(context='进入"我的"页面后')
        return profile_page

    def go_to_login_profile(self) -> "LoginProfilePage":
        self.click(self.MINE_TAB, step='点击"我的"进入登录个人界面')
        from pages.jianying_login import LoginProfilePage

        login_profile_page = LoginProfilePage(self.driver, step_screenshot=self._step_screenshot)
        login_profile_page.dismiss_known_popups(context='进入"我的"页面后')
        return login_profile_page


# ==================== Profile Page ====================
class ProfilePage(BasePage):
    """我的个人主页页面对象。"""

    DRAFT_TEXT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("草稿")',
    )
    CLOUD_SPACE_TEXT = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("云空间")',
    )
    MORE_BUTTON = (
        AppiumBy.ID,
        "com.lemon.lv:id/iv_profile_topbar_more",
    )

    def assert_loaded(self) -> None:
        self.assert_exists(self.DRAFT_TEXT, step='校验"我的"页面显示草稿')
        self.assert_exists(self.CLOUD_SPACE_TEXT, step='校验"我的"页面显示云空间')

    def open_more_menu(self) -> "ProfileMoreMenuPage":
        self.click(self.MORE_BUTTON, step='点击"三个横"按钮')
        more_menu_page = ProfileMoreMenuPage(self.driver, step_screenshot=self._step_screenshot)
        more_menu_page.dismiss_known_popups(context='进入"更多菜单"后')
        return more_menu_page


# ==================== More Menu Page ====================
class ProfileMoreMenuPage(BasePage):
    """我的页面右上角更多菜单页面对象。"""

    PRIVACY_POLICY_ITEM = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().resourceId("com.lemon.lv:id/p_more_item_title").text("隐私政策")',
    )

    def assert_loaded(self) -> None:
        self.assert_exists(self.PRIVACY_POLICY_ITEM, step='校验更多菜单显示"隐私政策"')

    def open_privacy_policy(self) -> "PrivacyPolicyPage":
        self.click(self.PRIVACY_POLICY_ITEM, step='点击"隐私政策"')
        privacy_policy_page = PrivacyPolicyPage(self.driver, step_screenshot=self._step_screenshot)
        privacy_policy_page.dismiss_known_popups(context='进入"隐私政策"页面后')
        return privacy_policy_page


# ==================== Privacy Policy Page ====================
class PrivacyPolicyPage(BasePage):
    """隐私政策页面对象。"""

    POLICY_TITLE = (
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiSelector().text("“剪映”隐私政策")',
    )

    def assert_loaded(self) -> None:
        self.assert_exists(self.POLICY_TITLE, step='校验进入"剪映"隐私政策页面')
