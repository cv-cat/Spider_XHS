# encoding: utf-8
"""对标账号批量爬取脚本。

扫码登录后，按关键词矩阵搜索笔记和用户，
将结果汇总为 JSON + Excel，供后续分析使用。
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path

from apis.xhs_pc_apis import XHS_Apis
from xhs_utils.data_util import handle_note_info, handle_user_info, save_to_xlsx
from xhs_utils.xhs_auth import XHSUnifiedAuth
from xhs_utils.anti_spider import SmartDelayStrategy
from loguru import logger

# ── 输出目录 ──────────────────────────────────────────────
OUTPUT_DIR = Path("crawl_output")

# ── 搜索关键词矩阵 ──────────────────────────────────────
# (关键词, 维度标签, 每个关键词爬取笔记数量)
NOTE_KEYWORDS = [
    # 健身核心 — 按收藏排序找高利他性内容
    ("女生健身", "健身核心", 40),
    ("女生增肌", "健身核心", 40),
    ("女生练背", "健身核心", 30),
    ("体态矫正", "健身核心", 30),
    ("健身饮食", "健身核心", 30),
    # 海外健身
    ("欧洲健身房", "海外健身", 30),
    ("海外健身", "海外健身", 30),
    ("留学生健身", "海外健身", 20),
    # 民族身份 — 确认蓝海程度
    ("藏族女孩", "民族身份", 20),
    ("少数民族留学生", "民族身份", 20),
    # 欧洲生活
    ("欧洲留学生活", "欧洲生活", 30),
    ("欧洲日常", "欧洲生活", 30),
    # 体态饮食
    ("增肌餐", "体态饮食", 30),
    ("健身餐", "体态饮食", 30),
    # 户外运动
    ("欧洲徒步", "户外运动", 20),
    ("户外运动女生", "户外运动", 20),
    # 视角差异 — 情绪共鸣爆款
    ("文化差异 留学", "视角差异", 30),
    ("外国人眼中的中国人", "视角差异", 20),
]

# (关键词, 维度标签, 每个关键词爬取用户数量)
USER_KEYWORDS = [
    ("女生健身", "健身核心", 15),
    ("女生增肌", "健身核心", 15),
    ("欧洲健身房", "海外健身", 15),
    ("海外健身", "海外健身", 15),
    ("藏族女孩", "民族身份", 15),
    ("欧洲留学生活", "欧洲生活", 15),
    ("欧洲日常", "欧洲生活", 15),
    ("户外运动女生", "户外运动", 15),
]

# 智能延迟策略（替代固定 2s）
delay_strategy = SmartDelayStrategy("conservative")

# "频繁"关键词检测
RATE_LIMIT_KEYWORDS = ["频繁", "操作过于频繁", "请稍后再试"]


def _sleep():
    delay = delay_strategy.get_delay()
    logger.debug(f"智能延迟 {delay:.1f}s (已请求 {delay_strategy.request_count}, 失败 {delay_strategy.failed_count})")
    time.sleep(delay)


def _is_rate_limited(msg: str) -> bool:
    """检查返回消息是否包含频率限制关键词。"""
    return any(kw in str(msg or "") for kw in RATE_LIMIT_KEYWORDS)


def _wait_rate_limit():
    """触发频率限制后等待 60-120s 再重试。"""
    wait = random.uniform(60, 120)
    logger.warning(f"检测到频率限制，等待 {wait:.0f}s ...")
    time.sleep(wait)


def _dump_debug(name: str, data):
    """保存原始数据用于调试。"""
    debug_dir = OUTPUT_DIR / "debug"
    debug_dir.mkdir(parents=True, exist_ok=True)
    path = debug_dir / f"{name}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)
    logger.debug(f"  原始数据已保存: {path}")


def crawl_notes(api: XHS_Apis) -> list[dict]:
    """按关键词矩阵搜索笔记，按收藏数排序，仅取图文。"""
    all_notes = []
    seen_ids = set()
    first_note_dump = True

    for keyword, dimension, num in NOTE_KEYWORDS:
        logger.info(f"[笔记搜索] {dimension} | {keyword} | 目标 {num} 条")

        # 带重试的搜索
        max_retries = 3
        success = False
        notes = []
        for attempt in range(1, max_retries + 1):
            # sort_type_choice=4 按收藏排序, note_type=2 仅图文
            success, msg, notes = api.search_some_note(
                query=keyword,
                require_num=num,
                sort_type_choice=4,
                note_type=2,
            )
            if success:
                delay_strategy.record_request(True)
                break

            delay_strategy.record_request(False)

            # 频繁检测 → 等待后重试
            if _is_rate_limited(msg):
                _wait_rate_limit()
                continue

            logger.warning(f"  搜索失败 (第{attempt}次): {msg}")
            _sleep()

        if not success:
            _sleep()
            continue

        # 首次搜索保存原始数据用于调试
        if first_note_dump and notes:
            _dump_debug("raw_note_search_sample", notes[:3])
            first_note_dump = False

        count = 0
        for raw in notes:
            try:
                # 搜索结果需要过滤非笔记类型，并补充 url 字段
                if raw.get("model_type") != "note":
                    continue
                raw["url"] = f"https://www.xiaohongshu.com/explore/{raw['id']}?xsec_token={raw.get('xsec_token', '')}"
                note = handle_note_info(raw)
                if note["note_id"] in seen_ids:
                    continue
                seen_ids.add(note["note_id"])
                note["search_keyword"] = keyword
                note["search_dimension"] = dimension
                # 计算收藏赞比
                liked = int(note.get("liked_count") or 0)
                collected = int(note.get("collected_count") or 0)
                note["collect_like_ratio"] = (
                    round(collected / liked, 3) if liked > 0 else 0
                )
                all_notes.append(note)
                count += 1
            except Exception as e:
                logger.debug(f"  解析笔记失败: {e}")
        logger.info(f"  获取 {count} 条（累计 {len(all_notes)} 条去重笔记）")
        _sleep()

    return all_notes


def crawl_users(api: XHS_Apis) -> list[dict]:
    """按关键词矩阵搜索用户。"""
    all_users = []
    seen_ids = set()
    first_user_dump = True

    for keyword, dimension, num in USER_KEYWORDS:
        logger.info(f"[用户搜索] {dimension} | {keyword} | 目标 {num} 个")

        # 带重试的搜索
        max_retries = 3
        success = False
        users = []
        for attempt in range(1, max_retries + 1):
            success, msg, users = api.search_some_user(
                query=keyword,
                require_num=num,
            )
            if success:
                delay_strategy.record_request(True)
                break

            delay_strategy.record_request(False)

            if _is_rate_limited(msg):
                _wait_rate_limit()
                continue

            logger.warning(f"  搜索失败 (第{attempt}次): {msg}")
            _sleep()

        if not success:
            _sleep()
            continue

        # 首次搜索保存原始数据用于调试
        if first_user_dump and users:
            _dump_debug("raw_user_search_sample", users[:3])
            first_user_dump = False

        count = 0
        for raw in users:
            try:
                user_id = raw.get("user_id") or raw.get("id", "")
                if user_id in seen_ids or not user_id:
                    continue
                seen_ids.add(user_id)
                # 尝试拉取详细资料
                _sleep()
                ok, detail_msg, info_json = api.get_user_info(user_id)
                if ok and info_json and "data" in info_json:
                    delay_strategy.record_request(True)
                    user = handle_user_info(info_json["data"], user_id)
                else:
                    delay_strategy.record_request(False)
                    # 频繁检测
                    if _is_rate_limited(detail_msg):
                        _wait_rate_limit()
                    # fallback: 用搜索结果的基础字段
                    user = {
                        "user_id": user_id,
                        "nickname": raw.get("nickname", ""),
                        "fans": raw.get("fstatus", ""),
                        "desc": raw.get("desc", ""),
                        "home_url": f"https://www.xiaohongshu.com/user/profile/{user_id}",
                    }
                user["search_keyword"] = keyword
                user["search_dimension"] = dimension
                all_users.append(user)
                count += 1
            except Exception as e:
                logger.debug(f"  解析用户失败: {e}")
        logger.info(f"  获取 {count} 个（累计 {len(all_users)} 个去重用户）")
        _sleep()

    return all_users


def save_results(notes: list[dict], users: list[dict]):
    """保存结果到 JSON 和 Excel。"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # JSON
    notes_path = OUTPUT_DIR / "notes.json"
    users_path = OUTPUT_DIR / "users.json"
    with open(notes_path, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2, default=str)
    with open(users_path, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2, default=str)
    logger.info(f"JSON 已保存: {notes_path}, {users_path}")

    # Excel — 笔记
    if notes:
        save_to_xlsx(notes, str(OUTPUT_DIR / "notes.xlsx"), type="note")

    # Excel — 用户
    if users:
        save_to_xlsx(users, str(OUTPUT_DIR / "users.xlsx"), type="user")

    # 按收藏赞比排序的 top 笔记摘要
    if notes:
        sorted_notes = sorted(
            notes,
            key=lambda n: n.get("collect_like_ratio", 0),
            reverse=True,
        )
        top_notes = sorted_notes[:50]
        summary_path = OUTPUT_DIR / "top_notes_by_collect_ratio.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(
                [
                    {
                        "title": n["title"],
                        "nickname": n["nickname"],
                        "liked_count": n["liked_count"],
                        "collected_count": n["collected_count"],
                        "collect_like_ratio": n["collect_like_ratio"],
                        "comment_count": n["comment_count"],
                        "note_url": n["note_url"],
                        "search_keyword": n["search_keyword"],
                        "search_dimension": n["search_dimension"],
                        "tags": n["tags"],
                    }
                    for n in top_notes
                ],
                f,
                ensure_ascii=False,
                indent=2,
            )
        logger.info(f"Top 50 高收藏赞比笔记: {summary_path}")

    # 按粉丝数排序的用户摘要
    if users:
        sorted_users = sorted(
            users,
            key=lambda u: int(u.get("fans") or 0) if str(u.get("fans", "0")).isdigit() else 0,
            reverse=True,
        )
        summary_path = OUTPUT_DIR / "top_users_by_fans.json"
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(
                [
                    {
                        "nickname": u.get("nickname"),
                        "fans": u.get("fans"),
                        "interaction": u.get("interaction"),
                        "desc": u.get("desc"),
                        "home_url": u.get("home_url"),
                        "ip_location": u.get("ip_location", ""),
                        "search_keyword": u.get("search_keyword"),
                        "search_dimension": u.get("search_dimension"),
                        "tags": u.get("tags", []),
                    }
                    for u in sorted_users
                ],
                f,
                ensure_ascii=False,
                indent=2,
            )
        logger.info(f"用户按粉丝排序: {summary_path}")


def main():
    print("=" * 60)
    print("对标账号批量爬取 — 扫码登录")
    print("=" * 60)

    auth = XHSUnifiedAuth.from_qrcode_login(show_in_terminal=True)
    try:
        api = XHS_Apis(auth.pc).bootstrap()

        print("\n▶ 开始搜索笔记...")
        notes = crawl_notes(api)
        print(f"  共获取 {len(notes)} 条去重笔记")

        print("\n▶ 开始搜索用户...")
        users = crawl_users(api)
        print(f"  共获取 {len(users)} 个去重用户")

        print("\n▶ 保存结果...")
        save_results(notes, users)

        print("\n" + "=" * 60)
        print(f"完成！结果保存在 {OUTPUT_DIR.resolve()}")
        print(f"  - notes.json / notes.xlsx    ({len(notes)} 条笔记)")
        print(f"  - users.json / users.xlsx    ({len(users)} 个用户)")
        print(f"  - top_notes_by_collect_ratio.json (收藏赞比 Top 50)")
        print(f"  - top_users_by_fans.json     (按粉丝排序)")
        print("=" * 60)
    finally:
        auth.close()


if __name__ == "__main__":
    main()
