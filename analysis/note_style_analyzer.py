#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书笔记风格分析工具
用于深度分析目标用户的写作风格，帮助模仿其笔记特点

功能：
1. 内容风格分析（标题、正文、标签）
2. 发布规律分析（时间、频率）
3. 互动效果分析（爆款内容识别）
4. 风格模板生成
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter
import re
from datetime import datetime
import jieba
from wordcloud import WordCloud
import matplotlib.font_manager as fm

plt.rcParams['font.sans-serif'] = ['PingFang SC', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 默认输出目录
OUTPUT_DIR = Path("crawl_output")


class NoteStyleAnalyzer:
    def __init__(self, excel_path):
        """
        初始化分析器
        :param excel_path: Excel文件路径
        """
        self.df = pd.read_excel(excel_path)
        self.setup_data()

    def setup_data(self):
        """数据预处理"""
        # 清理数据
        self.df['标题'] = self.df['标题'].fillna('')
        self.df['描述'] = self.df['描述'].fillna('')
        self.df['标签'] = self.df['标签'].fillna('[]')

        # 处理时间
        self.df['上传时间'] = pd.to_datetime(self.df['上传时间'])
        self.df['发布小时'] = self.df['上传时间'].dt.hour
        self.df['发布星期'] = self.df['上传时间'].dt.dayofweek
        self.df['发布月份'] = self.df['上传时间'].dt.month

        # 处理数值列，确保是数字类型
        numeric_columns = ['点赞数量', '收藏数量', '评论数量', '分享数量']
        for col in numeric_columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)

        # 计算综合热度分数
        self.df['热度分数'] = (
            self.df['点赞数量'] * 1.0 +
            self.df['收藏数量'] * 1.5 +
            self.df['评论数量'] * 2.0 +
            self.df['分享数量'] * 3.0
        )

        print(f"数据加载完成！共 {len(self.df)} 条笔记")
        print(f"用户昵称：{self.df['昵称'].iloc[0]}")
        print(f"数据时间范围：{self.df['上传时间'].min()} ~ {self.df['上传时间'].max()}")

    def analyze_title_style(self):
        """分析标题风格"""
        print("\n" + "=" * 50)
        print("标题风格分析")
        print("=" * 50)

        titles = self.df['标题'].tolist()

        # 标题长度分析
        title_lengths = [len(title) for title in titles]
        avg_length = np.mean(title_lengths)

        print(f"标题长度统计：")
        print(f"   平均长度：{avg_length:.1f} 字")
        print(f"   最短：{min(title_lengths)} 字")
        print(f"   最长：{max(title_lengths)} 字")
        print(f"   常见长度：{Counter(title_lengths).most_common(3)}")

        # Emoji使用分析
        emoji_pattern = re.compile(r'[\U0001F600-\U0001F64F\U0001F300-\U0001F5FF\U0001F680-\U0001F6FF\U0001F1E0-\U0001F1FF\U00002700-\U000027BF\U0001F900-\U0001F9FF\U0001F018-\U0001F270]')
        emoji_titles = [title for title in titles if emoji_pattern.search(title)]
        emoji_usage_rate = len(emoji_titles) / len(titles) * 100

        print(f"\nEmoji使用分析：")
        print(f"   使用率：{emoji_usage_rate:.1f}%")

        # 标点符号分析
        punctuation_patterns = {
            '感叹号': r'！|!',
            '问号': r'？|\?',
            '省略号': r'\.{3,}|…',
            '竖线': r'｜|\|',
            '括号': r'[（）\(\)]'
        }

        print(f"\n标点符号使用：")
        for name, pattern in punctuation_patterns.items():
            count = sum(1 for title in titles if re.search(pattern, title))
            rate = count / len(titles) * 100
            print(f"   {name}：{rate:.1f}%")

        # 常用词汇分析
        all_title_text = ' '.join(titles)
        words = jieba.lcut(all_title_text)
        words = [word for word in words if len(word) > 1 and word not in ['的', '了', '是', '在', '有', '我', '你', '他']]

        print(f"\n高频词汇Top10：")
        word_freq = Counter(words)
        for word, count in word_freq.most_common(10):
            print(f"   {word}：{count}次")

        return {
            'avg_length': avg_length,
            'emoji_rate': emoji_usage_rate,
            'top_words': word_freq.most_common(10)
        }

    def analyze_content_style(self):
        """分析正文内容风格"""
        print("\n" + "=" * 50)
        print("正文内容风格分析")
        print("=" * 50)

        contents = self.df['描述'].tolist()

        # 内容长度分析
        content_lengths = [len(content) for content in contents]
        avg_length = np.mean(content_lengths)

        print(f"正文长度统计：")
        print(f"   平均长度：{avg_length:.1f} 字")
        print(f"   最短：{min(content_lengths)} 字")
        print(f"   最长：{max(content_lengths)} 字")

        # 段落结构分析
        paragraph_counts = [content.count('\n') + 1 for content in contents]
        avg_paragraphs = np.mean(paragraph_counts)

        print(f"\n段落结构：")
        print(f"   平均段落数：{avg_paragraphs:.1f}个")

        # 话题标签使用分析
        hashtag_pattern = r'#[^#\s]+#?'
        hashtag_usage = sum(1 for content in contents if re.search(hashtag_pattern, content))
        hashtag_rate = hashtag_usage / len(contents) * 100

        print(f"\n话题标签使用：")
        print(f"   使用率：{hashtag_rate:.1f}%")

        # 提取所有话题标签
        all_hashtags = []
        for content in contents:
            hashtags = re.findall(hashtag_pattern, content)
            all_hashtags.extend(hashtags)

        if all_hashtags:
            hashtag_freq = Counter(all_hashtags)
            print(f"   常用话题标签：")
            for tag, count in hashtag_freq.most_common(5):
                print(f"     {tag}：{count}次")

        return {
            'avg_length': avg_length,
            'avg_paragraphs': avg_paragraphs,
            'hashtag_rate': hashtag_rate
        }

    def analyze_tags(self):
        """分析标签使用特点"""
        print("\n" + "=" * 50)
        print("标签使用分析")
        print("=" * 50)

        all_tags = []
        tag_counts_per_note = []

        for tag_str in self.df['标签']:
            try:
                # 处理标签字符串
                tag_str = str(tag_str).replace("'", '"')
                if tag_str.startswith('[') and tag_str.endswith(']'):
                    tags = eval(tag_str)
                    if isinstance(tags, list):
                        all_tags.extend(tags)
                        tag_counts_per_note.append(len(tags))
                    else:
                        tag_counts_per_note.append(0)
                else:
                    tag_counts_per_note.append(0)
            except Exception:
                tag_counts_per_note.append(0)

        tag_freq = Counter()
        if tag_counts_per_note:
            avg_tags = np.mean(tag_counts_per_note)
            print(f"标签使用统计：")
            print(f"   平均每篇：{avg_tags:.1f}个标签")
            print(f"   最多使用：{max(tag_counts_per_note)}个标签")

        if all_tags:
            tag_freq = Counter(all_tags)
            print(f"\n热门标签Top15：")
            for tag, count in tag_freq.most_common(15):
                print(f"   #{tag}：{count}次")

        return {
            'avg_tags': np.mean(tag_counts_per_note) if tag_counts_per_note else 0,
            'top_tags': tag_freq.most_common(15) if all_tags else []
        }

    def analyze_posting_patterns(self):
        """分析发布规律"""
        print("\n" + "=" * 50)
        print("发布时间规律分析")
        print("=" * 50)

        # 发布时间分布
        hour_counts = Counter(self.df['发布小时'])
        print(f"最佳发布时间段：")
        for hour, count in sorted(hour_counts.items()):
            print(f"   {hour:02d}:00 - {count}篇")

        # 星期分布
        weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        weekday_counts = Counter(self.df['发布星期'])
        print(f"\n星期发布偏好：")
        for day, count in sorted(weekday_counts.items()):
            print(f"   {weekday_names[day]}：{count}篇")

        # 内容类型分布
        type_counts = Counter(self.df['笔记类型'])
        print(f"\n内容类型偏好：")
        for content_type, count in type_counts.items():
            rate = count / len(self.df) * 100
            print(f"   {content_type}：{count}篇 ({rate:.1f}%)")

        return {
            'best_hours': hour_counts.most_common(3),
            'best_weekdays': weekday_counts.most_common(3),
            'content_types': type_counts
        }

    def analyze_hot_content(self, top_n=10):
        """分析爆款内容特征"""
        print("\n" + "=" * 50)
        print(f"爆款内容分析 (Top {top_n})")
        print("=" * 50)

        # 按热度分数排序
        hot_notes = self.df.nlargest(top_n, '热度分数')

        print(f"热度分数排行榜：")
        for i, (_, note) in enumerate(hot_notes.iterrows(), 1):
            print(f"{i:2d}. [{note['笔记类型']}] {note['标题']}")
            print(f"    likes={note['点赞数量']} collects={note['收藏数量']} comments={note['评论数量']} shares={note['分享数量']}")
            print(f"    热度分数：{note['热度分数']:.0f}")
            print()

        # 分析爆款特征
        print(f"爆款内容特征分析：")

        # 标题长度
        hot_title_lengths = [len(title) for title in hot_notes['标题']]
        avg_hot_length = np.mean(hot_title_lengths)
        overall_avg = np.mean([len(title) for title in self.df['标题']])
        print(f"   标题长度：{avg_hot_length:.1f}字 (全部平均：{overall_avg:.1f}字)")

        # 内容类型
        hot_types = Counter(hot_notes['笔记类型'])
        print(f"   内容类型偏好：{dict(hot_types)}")

        # 发布时间
        hot_hours = Counter(hot_notes['发布小时'])
        print(f"   发布时间偏好：{hot_hours.most_common(3)}")

        return hot_notes

    def generate_style_template(self):
        """生成风格模板"""
        print("\n" + "=" * 50)
        print("个人风格模板生成")
        print("=" * 50)

        # 基于分析结果生成模板
        title_analysis = self.analyze_title_style()
        content_analysis = self.analyze_content_style()
        tag_analysis = self.analyze_tags()
        time_analysis = self.analyze_posting_patterns()

        template = f"""
【{self.df['昵称'].iloc[0]}】笔记风格模板

标题特征：
   - 长度：{title_analysis['avg_length']:.0f}字左右
   - Emoji使用率：{title_analysis['emoji_rate']:.0f}%
   - 高频词汇：{', '.join([word for word, _ in title_analysis['top_words'][:5]])}

正文特征：
   - 长度：{content_analysis['avg_length']:.0f}字左右
   - 段落数：{content_analysis['avg_paragraphs']:.0f}个
   - 话题标签使用率：{content_analysis['hashtag_rate']:.0f}%

标签使用：
   - 每篇平均：{tag_analysis['avg_tags']:.1f}个标签
   - 常用标签：{', '.join([f'#{tag}' for tag, _ in tag_analysis['top_tags'][:8]])}

发布规律：
   - 最佳时间：{time_analysis['best_hours'][0][0]}点-{time_analysis['best_hours'][1][0]}点
   - 内容类型：{max(time_analysis['content_types'], key=time_analysis['content_types'].get)}为主

模仿建议：
   1. 标题要有亮点，适当使用emoji和符号
   2. 正文保持适中长度，注意段落分隔
   3. 善用话题标签增加曝光
   4. 选择合适的发布时间
   5. 保持内容的个人特色和一致性
        """

        print(template)

        # 保存模板到 crawl_output/
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        template_file = OUTPUT_DIR / f'style_template_{self.df["用户id"].iloc[0]}.txt'
        with open(template_file, 'w', encoding='utf-8') as f:
            f.write(template)

        print(f"\n风格模板已保存到：{template_file}")

        return template


def main():
    """主函数"""
    print("小红书笔记风格分析工具")
    print("=" * 50)

    if len(sys.argv) > 1:
        excel_path = sys.argv[1]
    else:
        excel_path = "crawl_output/notes.xlsx"

    try:
        analyzer = NoteStyleAnalyzer(excel_path)

        # 执行各项分析
        analyzer.analyze_title_style()
        analyzer.analyze_content_style()
        analyzer.analyze_tags()
        analyzer.analyze_posting_patterns()
        analyzer.analyze_hot_content()
        analyzer.generate_style_template()

        print("\n分析完成！")
        print("现在你可以根据分析结果来模仿这位用户的笔记风格了！")

    except FileNotFoundError:
        print("找不到Excel文件，请检查文件路径")
    except Exception as e:
        print(f"分析过程中出现错误：{e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
