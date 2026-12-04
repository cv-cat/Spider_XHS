# -*- coding: utf-8 -*-
"""
analysis — 小红书内容分析工具包

提供从 Excel 爬取结果到风格模仿生成的完整分析链：

    DeepContentAnalyzer   深度内容分析（情感/心理/语言/价值观）
    NoteStyleAnalyzer     笔记风格分析（标题/热度/发布规律）
    StyleMimicGenerator   风格模仿生成（基于 JSON 模板）
    SimpleStyleGenerator  简化版生成器
    ExcelMerger           Excel 合并工具
"""

from analysis.deep_content_analyzer import DeepContentAnalyzer
from analysis.note_style_analyzer import NoteStyleAnalyzer
from analysis.style_mimic_generator import StyleMimicGenerator
from analysis.simple_style_generator import SimpleStyleGenerator
from analysis.excel_merger import ExcelMerger

__all__ = [
    "DeepContentAnalyzer",
    "NoteStyleAnalyzer",
    "StyleMimicGenerator",
    "SimpleStyleGenerator",
    "ExcelMerger",
]
