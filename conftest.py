from __future__ import annotations

from pathlib import Path

import pytest
from dotenv import load_dotenv

from drivers.driver_factory import create_driver, quit_driver
from pages.jianying_popup_handler import JianYingPopupHandler
from utils.config_loader import load_config
from utils.logger import get_log_paths, get_logger, setup_logger

try:
    import allure
    from allure_commons.types import AttachmentType
except Exception:  # pragma: no cover
    allure = None
    AttachmentType = None


@pytest.fixture(scope="session", autouse=True)
def _load_env() -> None:
    """自动加载 .env（如果存在）。"""
    setup_logger()
    logger = get_logger()
    log_paths = get_log_paths()
    logger.info("pytest 会话启动，日志文件 latest={}, history={}", log_paths.latest_log, log_paths.history_log)
    env_path = Path(__file__).resolve().parent / ".env"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        logger.info("已加载 .env 文件：{}", env_path)
    else:
        # 没有 .env 也可以，只要环境变量已设置
        load_dotenv()
        logger.info("未找到项目 .env，已尝试加载系统环境变量")


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--config",
        action="store",
        default=str(Path("config")),
        help="Path to yaml config dir or file, default: config/",
    )
    parser.addoption(
        "--step-screenshot",
        action="store_true",
        default=False,
        help="Attach screenshot for key steps (BasePage click/input). You can also set ALLURE_STEP_SCREENSHOT=1.",
    )


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """用例失败时自动截图并附加到 Allure。

    - 触发时机：case 的 setup/call/teardown 任意阶段失败
    - driver 获取方式：优先 item.driver，其次从 fixture funcargs 里拿
    """
    outcome = yield
    rep = outcome.get_result()

    if not rep.failed:
        return

    if allure is None or AttachmentType is None:
        return

    drv = getattr(item, "driver", None)
    if drv is None:
        drv = getattr(item, "funcargs", {}).get("driver")

    if drv is None:
        return

    try:
        png = drv.get_screenshot_as_png()
        allure.attach(
            png,
            name=f"失败截图_{rep.when}",
            attachment_type=AttachmentType.PNG,
        )
    except Exception:
        pass

    try:
        page_source = drv.page_source or ""
        allure.attach(
            page_source,
            name=f"page_source_{rep.when}",
            attachment_type=AttachmentType.XML,
        )
    except Exception:
        pass

    try:
        log_paths = get_log_paths()
        if log_paths.latest_log.exists():
            allure.attach.file(
                str(log_paths.latest_log),
                name=f"日志_{rep.when}",
                attachment_type=AttachmentType.TEXT,
            )
    except Exception:
        pass


@pytest.fixture(scope="function")
def driver(request: pytest.FixtureRequest):
    logger = get_logger()
    config_path = request.config.getoption("--config")
    logger.info("准备加载配置并创建 driver，config_path={}", config_path)
    cfg = load_config(config_path)

    drv = create_driver(cfg)

    # 让 hook（pytest_runtest_makereport）可以直接取到 driver
    request.node.driver = drv

    # 将“是否开启步骤截图”透传给 Page 层（BasePage 内部会读取这个字段）
    request.node.step_screenshot = bool(request.config.getoption("--step-screenshot"))
    logger.info("driver 已就绪，step_screenshot={}", request.node.step_screenshot)

    app_package = (cfg.raw.get("appPackage") or "").strip()
    if app_package:
        try:
            logger.info("尝试重启应用以回到稳定首页态，appPackage={}", app_package)
            drv.terminate_app(app_package)
            drv.activate_app(app_package)
            logger.info("应用已重新拉起，appPackage={}", app_package)
        except Exception:
            logger.exception("重启应用失败，继续沿用当前应用状态")

    popup_handler = JianYingPopupHandler(drv, step_screenshot=request.node.step_screenshot)
    popup_handler.dismiss_known_popups(context="应用启动后")
    popup_handler.dismiss_known_popups(context="应用启动后系统弹窗")

    yield drv

    logger.info("测试结束，开始回收 driver")
    quit_driver(drv)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item: pytest.Item) -> None:
    get_logger().info("开始执行用例：{}", item.nodeid)


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_logreport(report: pytest.TestReport) -> None:
    if report.when != "call":
        return
    get_logger().info(
        "用例执行完成：nodeid={}, outcome={}, duration={:.2f}s",
        report.nodeid,
        report.outcome,
        report.duration,
    )
