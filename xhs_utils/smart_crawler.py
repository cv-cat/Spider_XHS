# -*- coding: utf-8 -*-
"""
智能爬虫封装 — 适配新 API 的反爬模式

基于旧版 Data_Spider 的反爬策略，使用新版 XHS_Apis 认证体系。
提供单笔记爬取（带重试）、分批爬取、用户全量爬取并保存 Excel 等功能。
"""

import random
import time
from pathlib import Path

from loguru import logger

from apis.xhs_pc_apis import XHS_Apis
from xhs_utils.data_util import handle_note_info, save_to_xlsx
from xhs_utils.anti_spider import SmartDelayStrategy

# 默认输出目录
OUTPUT_DIR = Path("crawl_output")

# 批处理配置
BATCH_SIZE = 10
BATCH_DELAY_MIN = 30
BATCH_DELAY_MAX = 60

# "频繁"关键词检测
RATE_LIMIT_KEYWORDS = ["频繁", "操作过于频繁", "请稍后再试"]
RATE_LIMIT_WAIT_MIN = 60
RATE_LIMIT_WAIT_MAX = 120


class SmartCrawler:
    """
    智能爬虫封装。

    接收一个已认证并 bootstrap 过的 XHS_Apis 实例，所有请求自动附带
    SmartDelayStrategy 智能延迟和重试逻辑。

    用法示例::

        auth = XHSUnifiedAuth.from_qrcode_login(show_in_terminal=True)
        api  = XHS_Apis(auth.pc).bootstrap()
        crawler = SmartCrawler(api, mode="conservative")

        note = crawler.crawl_note(url)
        notes = crawler.crawl_notes_batch(url_list)
        crawler.crawl_user_all_notes(user_url)
    """

    def __init__(self, api: XHS_Apis, mode: str = "conservative"):
        self.api = api
        self.delay = SmartDelayStrategy(mode)

    # ── 内部工具 ──────────────────────────────────────────────

    def _smart_sleep(self, is_retry: bool = False):
        """执行智能延迟"""
        delay = self.delay.get_delay(
            is_retry=is_retry,
            failed_recently=self.delay.failed_count > 0,
        )
        logger.debug(f"智能延迟 {delay:.1f}s (已请求 {self.delay.request_count} 次, 失败 {self.delay.failed_count} 次)")
        time.sleep(delay)

    @staticmethod
    def _is_rate_limited(msg: str) -> bool:
        """检查是否触发频率限制"""
        if not msg:
            return False
        return any(kw in str(msg) for kw in RATE_LIMIT_KEYWORDS)

    def _wait_rate_limit(self):
        """触发频率限制后等待"""
        wait = random.uniform(RATE_LIMIT_WAIT_MIN, RATE_LIMIT_WAIT_MAX)
        logger.warning(f"检测到频率限制，等待 {wait:.0f}s ...")
        time.sleep(wait)

    # ── 单笔记爬取 ────────────────────────────────────────────

    def crawl_note(self, note_url: str, max_retries: int = 3, proxies=None) -> dict | None:
        """
        爬取单条笔记详情，带 3 次重试 + "频繁"检测。

        :param note_url: 完整笔记 URL
        :param max_retries: 最大重试次数
        :param proxies: 代理配置
        :return: handle_note_info 处理后的字典，失败返回 None
        """
        for attempt in range(1, max_retries + 1):
            try:
                self._smart_sleep(is_retry=(attempt > 1))
                success, msg, res_json = self.api.get_note_info(note_url, proxies)

                if success and res_json:
                    note_data = res_json['data']['items'][0]
                    note_data['url'] = note_url
                    note_info = handle_note_info(note_data)
                    self.delay.record_request(True)
                    logger.info(f"爬取成功: {note_info.get('title', '')[:30]}")
                    return note_info

                # 检查是否触发频率限制
                if self._is_rate_limited(msg):
                    self.delay.record_request(False)
                    self._wait_rate_limit()
                    continue

                self.delay.record_request(False)
                logger.warning(f"爬取失败 (第{attempt}次): {msg}")

            except Exception as e:
                self.delay.record_request(False)
                logger.warning(f"爬取异常 (第{attempt}次): {e}")

        logger.error(f"笔记爬取失败（已重试{max_retries}次）: {note_url}")
        return None

    # ── 批量爬取 ──────────────────────────────────────────────

    def crawl_notes_batch(self, urls: list[str], proxies=None) -> list[dict]:
        """
        分批爬取笔记列表（每批 BATCH_SIZE 条，批间等待 30-60s）。

        :param urls: 笔记 URL 列表
        :param proxies: 代理配置
        :return: 成功爬取的笔记信息列表
        """
        results = []
        total = len(urls)

        for batch_start in range(0, total, BATCH_SIZE):
            batch_end = min(batch_start + BATCH_SIZE, total)
            batch_urls = urls[batch_start:batch_end]
            batch_num = batch_start // BATCH_SIZE + 1
            total_batches = (total + BATCH_SIZE - 1) // BATCH_SIZE

            logger.info(f"批次 {batch_num}/{total_batches} — 爬取 {len(batch_urls)} 条笔记")

            for url in batch_urls:
                note = self.crawl_note(url, proxies=proxies)
                if note:
                    results.append(note)

            # 批间等待（非最后一批）
            if batch_end < total:
                batch_wait = random.uniform(BATCH_DELAY_MIN, BATCH_DELAY_MAX)
                logger.info(f"批间等待 {batch_wait:.0f}s ...")
                time.sleep(batch_wait)

        logger.info(f"批量爬取完成: {len(results)}/{total} 条成功")
        return results

    # ── 用户全量爬取 ──────────────────────────────────────────

    def crawl_user_all_notes(
        self,
        user_url: str,
        output_dir: str | Path | None = None,
        proxies=None,
    ) -> tuple[list[dict], Path | None]:
        """
        获取用户笔记列表 -> 分批爬详情 -> 保存 Excel。

        :param user_url: 用户主页 URL（含 xsec_token）
        :param output_dir: 输出目录，默认 crawl_output/
        :param proxies: 代理配置
        :return: (笔记列表, Excel 路径) 或 ([], None)
        """
        output_dir = Path(output_dir) if output_dir else OUTPUT_DIR
        output_dir.mkdir(parents=True, exist_ok=True)

        # 1. 获取笔记列表
        logger.info(f"获取用户笔记列表: {user_url}")
        self._smart_sleep()
        success, msg, note_list = self.api.get_user_all_notes(user_url, proxies)

        if not success or not note_list:
            logger.error(f"获取笔记列表失败: {msg}")
            return [], None

        logger.info(f"用户共有 {len(note_list)} 条笔记")

        # 2. 构建笔记 URL 列表
        urls = []
        for simple_note in note_list:
            note_id = simple_note.get('note_id') or simple_note.get('id', '')
            xsec_token = simple_note.get('xsec_token', '')
            if note_id:
                url = f"https://www.xiaohongshu.com/explore/{note_id}?xsec_token={xsec_token}"
                urls.append(url)

        # 3. 分批爬取详情
        notes = self.crawl_notes_batch(urls, proxies=proxies)

        if not notes:
            logger.warning("没有成功爬取到任何笔记详情")
            return [], None

        # 4. 保存 Excel
        # 使用 user_url 中的 user_id 作为文件名
        import urllib.parse
        parsed = urllib.parse.urlparse(user_url)
        user_id = parsed.path.split("/")[-1]
        excel_path = output_dir / f"{user_id}_notes.xlsx"

        save_to_xlsx(notes, str(excel_path), type='note')
        logger.info(f"数据已保存: {excel_path} ({len(notes)} 条)")

        return notes, excel_path
