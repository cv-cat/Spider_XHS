# -*- coding: utf-8 -*-
"""
小红书爬虫反反爬虫配置文件
提供多种反爬虫策略，解决"操作过于频繁"问题
"""

import random
import time
from typing import Dict, List, Optional


class AntiSpiderConfig:
    """反爬虫配置类"""

    # 基础延迟配置
    DELAY_CONFIG = {
        "conservative": {"min": 5, "max": 12},     # 保守模式：5-12秒
        "normal": {"min": 3, "max": 8},             # 正常模式：3-8秒
        "aggressive": {"min": 1, "max": 3},         # 激进模式：1-3秒（容易被封）
    }

    # 请求头池
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:123.0) Gecko/20100101 Firefox/123.0",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15"
    ]

    # 免费代理池（示例，实际使用时需要替换为有效代理）
    FREE_PROXIES: List[str] = [
        # "http://proxy1:port",
        # "http://proxy2:port",
        # 添加你的代理地址
    ]

    @staticmethod
    def get_random_delay(mode: str = "normal") -> float:
        """获取随机延迟时间"""
        config = AntiSpiderConfig.DELAY_CONFIG.get(mode, AntiSpiderConfig.DELAY_CONFIG["normal"])
        return random.uniform(config["min"], config["max"])

    @staticmethod
    def get_random_user_agent() -> str:
        """获取随机User-Agent"""
        return random.choice(AntiSpiderConfig.USER_AGENTS)

    @staticmethod
    def get_random_proxy() -> Optional[Dict]:
        """获取随机代理"""
        if not AntiSpiderConfig.FREE_PROXIES:
            return None
        proxy = random.choice(AntiSpiderConfig.FREE_PROXIES)
        return {
            'http': proxy,
            'https': proxy
        }


class SmartDelayStrategy:
    """智能延迟策略"""

    def __init__(self, mode: str = "normal"):
        self.mode = mode
        self.request_count = 0
        self.failed_count = 0
        self.last_request_time = 0

    def get_delay(self, is_retry: bool = False, failed_recently: bool = False) -> float:
        """
        根据情况动态计算延迟时间
        :param is_retry: 是否为重试请求
        :param failed_recently: 最近是否失败过
        """
        base_delay = AntiSpiderConfig.get_random_delay(self.mode)

        # 重试时增加延迟
        if is_retry:
            base_delay *= random.uniform(3, 6)

        # 最近失败过，增加延迟
        if failed_recently:
            base_delay *= random.uniform(2, 4)

        # 请求频率控制
        if self.request_count > 0 and self.request_count % 5 == 0:
            base_delay += random.uniform(10, 30)

        # 失败次数控制
        if self.failed_count > 2:
            base_delay += self.failed_count * random.uniform(5, 15)

        return base_delay

    def record_request(self, success: bool):
        """记录请求结果"""
        self.request_count += 1
        self.last_request_time = time.time()

        if not success:
            self.failed_count += 1
        else:
            self.failed_count = max(0, self.failed_count - 1)  # 成功时减少失败计数


def get_anti_spider_recommendations():
    """获取反爬虫建议"""
    return {
        "基础设置": [
            "使用3-8秒随机延迟",
            "每5个请求增加额外延迟",
            "遇到频率限制时等待1-2分钟"
        ],
        "进阶策略": [
            "使用代理池轮换IP地址",
            "随机化User-Agent",
            "分时段爬取（避开高峰期）",
            "设置并发限制"
        ],
        "应急措施": [
            "遇到限制立即停止1-2小时",
            "更换cookie（重新登录）",
            "使用不同账号轮换",
            "降低爬取频率"
        ],
        "代理服务推荐": [
            "付费代理池（推荐）",
            "住宅IP代理",
            "轮换代理服务"
        ]
    }
