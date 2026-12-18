#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书完整分析流程入口：爬取 -> 分析 -> 生成

流程：
1. 扫码登录
2. 输入目标用户链接 -> SmartCrawler 爬取所有笔记 -> 保存 Excel
3. DeepContentAnalyzer 深度分析 -> 保存 JSON 模板
4. NoteStyleAnalyzer 风格分析 -> 保存文本模板
5. StyleMimicGenerator 基于模板生成示例笔记
"""

from pathlib import Path

from apis.xhs_pc_apis import XHS_Apis
from xhs_utils.xhs_auth import XHSUnifiedAuth
from xhs_utils.smart_crawler import SmartCrawler
from analysis import DeepContentAnalyzer, NoteStyleAnalyzer, StyleMimicGenerator


OUTPUT_DIR = Path("crawl_output")


def main():
    print("=" * 60)
    print("小红书完整流程：爬取 -> 分析 -> 生成")
    print("=" * 60)

    # ── Step 1: 扫码登录 ──────────────────────────────────
    print("\n[Step 1] 扫码登录")
    auth = XHSUnifiedAuth.from_qrcode_login(show_in_terminal=True)

    try:
        api = XHS_Apis(auth.pc).bootstrap()
        crawler = SmartCrawler(api, mode="conservative")

        # ── Step 2: 爬取目标用户 ──────────────────────────
        print("\n[Step 2] 爬取目标用户笔记")
        user_url = input("请输入目标用户链接（含 xsec_token）: ").strip()
        if not user_url:
            print("用户链接不能为空，退出。")
            return

        notes, excel_path = crawler.crawl_user_all_notes(user_url)
        if not notes or not excel_path:
            print("爬取失败或未获取到任何笔记，退出。")
            return
        print(f"  爬取完成: {len(notes)} 条笔记 -> {excel_path}")

        # ── Step 3: 深度内容分析 ──────────────────────────
        print("\n[Step 3] 深度内容分析")
        analyzer = DeepContentAnalyzer(str(excel_path))
        deep_template = analyzer.generate_deep_insights()

        # 找到生成的 JSON 模板路径
        user_id = notes[0].get("user_id", "unknown")
        json_path = OUTPUT_DIR / f"deep_style_template_{user_id}.json"
        if not json_path.exists():
            # 兜底：搜索 crawl_output/ 中的模板
            templates = list(OUTPUT_DIR.glob("deep_style_template_*.json"))
            if templates:
                json_path = templates[-1]
            else:
                print("深度分析模板文件未找到，跳过生成步骤。")
                return
        print(f"  深度分析完成 -> {json_path}")

        # ── Step 4: 笔记风格分析 ──────────────────────────
        print("\n[Step 4] 笔记风格分析")
        style_analyzer = NoteStyleAnalyzer(str(excel_path))
        style_analyzer.generate_style_template()
        print("  风格分析完成")

        # ── Step 5: 风格模仿生成 ──────────────────────────
        print("\n[Step 5] 风格模仿生成示例")
        generator = StyleMimicGenerator(str(json_path))

        themes = ["旅行体验", "生活感悟", None]
        for i, theme in enumerate(themes, 1):
            print(f"\n--- 示例 {i} (主题: {theme or '随机'}) ---")
            post = generator.generate_complete_post(theme)

        # ── 完成 ──────────────────────────────────────────
        print("\n" + "=" * 60)
        print("全流程完成！")
        print(f"  Excel 数据:   {excel_path}")
        print(f"  深度分析模板: {json_path}")
        print(f"  输出目录:     {OUTPUT_DIR.resolve()}")
        print("=" * 60)

    finally:
        auth.close()


if __name__ == "__main__":
    main()
