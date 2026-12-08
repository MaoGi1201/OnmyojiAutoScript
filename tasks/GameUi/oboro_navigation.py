# This Python file uses the following encoding: utf-8
"""庭院探索入口被胧车挂机图标遮挡时的进入处理。

- 有「确认」：点确认 -> 点获得奖励弹窗上的确认（同一按钮）-> 等黄色返回出现 -> 点黄色返回；
- 没有确认只有「暂停」：挂机进行中，点暂停后胧车自己回到探索主页；
- 都不是：交回原失败流程，不乱点。
"""
import time

from module.logger import logger
from tasks.GameUi.assets import GameUiAssets
from tasks.GlobalGame.assets import GlobalGameAssets


def click_exploration_by_coord(task):
    """按当前皮肤「探索」入口区域的中心点击。
    """
    x, y, width, height = GameUiAssets.I_MAIN_GOTO_EXPLORATION.roi_front
    click_x, click_y = x + width // 2, y + height // 2
    logger.info(f'Oboroguruma covers the exploration entry, click ({click_x}, {click_y}) by position')
    task.device.click(x=click_x, y=click_y, control_name='MAIN_OBORO_GOTO_EXPLORATION')


def resolve_oboro_overlay(task) -> bool:
    """盲点入口后把胧车浮层处理掉，回到探索主页。

    时序：确认（结算页）-> 确认（获得奖励弹窗）-> 胧车挂机主页 -> 黄色返回。

    Returns:
        是否已经把遮挡处理完（后续由导航层校验是否真的到了探索主页）。
    """
    if task.wait_until_appear(GameUiAssets.I_OBORO_SETTLE_CONFIRM, wait_time=3):
        task.appear_then_click(GameUiAssets.I_OBORO_SETTLE_CONFIRM)
        # 点完确认弹出「获得奖励」
        time.sleep(1)
        task.appear_then_click(GameUiAssets.I_OBORO_SETTLE_CONFIRM)
        if task.wait_until_appear(GlobalGameAssets.I_UI_BACK_YELLOW, wait_time=5):
            return task.appear_then_click(GlobalGameAssets.I_UI_BACK_YELLOW)
        logger.warning('Oboroguruma back button not found after settlement')
        return False
    if task.wait_until_appear(GameUiAssets.I_OBORO_PAUSE, wait_time=2):
        # 挂机进行中：暂停后胧车自己回到探索主页，没有二次确认
        return task.appear_then_click(GameUiAssets.I_OBORO_PAUSE)
    return task.appear(GameUiAssets.I_CHECK_EXPLORATION)


def handle_main_goto_exploration(task) -> bool:
    """page_main -> page_exploration 的自定义动作。"""
    if task.appear(GameUiAssets.I_MAIN_GOTO_EXPLORATION):
        return task.appear_then_click(GameUiAssets.I_MAIN_GOTO_EXPLORATION, interval=0.8)
    if not task.appear(GameUiAssets.I_MAIN_OBORO_ICON):
        # 不是胧车遮挡（可能是别的浮层），不要把失败掩盖掉
        return False
    click_exploration_by_coord(task)
    return resolve_oboro_overlay(task)
