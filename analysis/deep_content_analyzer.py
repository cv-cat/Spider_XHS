#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书深度内容分析工具
从心理学、语言学、传播学、社会学等多维度深度解析用户特征

分析维度：
1. 情感心理分析 - 情感倾向、心理状态、人格特征
2. 语言风格分析 - 修辞手法、表达习惯、文本特征
3. 价值观分析 - 世界观、人生观、社会立场
4. 内容策略分析 - 传播策略、互动模式、品牌建设
5. 深层主题挖掘 - 潜在动机、核心关注、隐含意图
6. 社交人格分析 - 在线人格、社交模式、自我呈现
"""

import sys
from pathlib import Path

import pandas as pd
import numpy as np
import jieba
import jieba.posseg as pseg
from collections import Counter, defaultdict
import re
from textstat import flesch_reading_ease
from snownlp import SnowNLP
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import json

plt.rcParams['font.sans-serif'] = ['PingFang SC', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# 默认输出目录
OUTPUT_DIR = Path("crawl_output")


class DeepContentAnalyzer:
    def __init__(self, excel_path):
        """深度内容分析器初始化"""
        self.df = pd.read_excel(excel_path)
        self.setup_data()
        self.setup_lexicons()

    def setup_data(self):
        """数据预处理"""
        self.df['标题'] = self.df['标题'].fillna('')
        self.df['描述'] = self.df['描述'].fillna('')
        self.df['全文'] = self.df['标题'] + ' ' + self.df['描述']

        # 处理数值列
        numeric_columns = ['点赞数量', '收藏数量', '评论数量', '分享数量']
        for col in numeric_columns:
            self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)

        print(f"深度分析初始化完成 | 用户：{self.df['昵称'].iloc[0]} | 样本：{len(self.df)}篇")

    def setup_lexicons(self):
        """设置情感词典和分析词库"""
        # 情感词典
        self.emotion_words = {
            '积极情感': ['开心', '快乐', '兴奋', '感动', '幸福', '满足', '惊喜', '温暖', '美好', '享受', '喜欢', '爱', '感谢', '赞', '棒', '好'],
            '消极情感': ['难过', '伤心', '失望', '痛苦', '焦虑', '压抑', '疲惫', '孤独', '无奈', '困惑', '烦恼', '担心', '害怕', '讨厌'],
            '中性情感': ['思考', '观察', '记录', '分享', '了解', '发现', '体验', '感受', '回忆', '总结']
        }

        # 心理状态词典
        self.psychological_states = {
            '自信型': ['自信', '确定', '肯定', '坚持', '相信', '决定', '选择', '主动', '积极', '勇敢'],
            '犹豫型': ['可能', '也许', '大概', '好像', '似乎', '或许', '不确定', '犹豫', '纠结', '考虑'],
            '反思型': ['反思', '思考', '总结', '回顾', '感悟', '领悟', '明白', '理解', '意识到', '发现'],
            '表达型': ['分享', '告诉', '推荐', '建议', '提醒', '呼吁', '倡导', '呈现', '展示', '记录']
        }

        # 价值观词典
        self.value_words = {
            '个人主义': ['自由', '独立', '个性', '自我', '选择', '个人', '独特', '与众不同', '做自己'],
            '集体主义': ['团队', '大家', '共同', '一起', '合作', '分享', '社区', '集体', '我们'],
            '物质主义': ['金钱', '消费', '购买', '品牌', '奢侈', '价格', '便宜', '贵', '性价比'],
            '精神主义': ['心灵', '精神', '内心', '灵魂', '冥想', '禅', '哲学', '思辨', '境界'],
            '享乐主义': ['享受', '快乐', '放松', '度假', '娱乐', '玩', '爽', '舒服', '惬意'],
            '成就导向': ['成功', '目标', '努力', '奋斗', '进步', '提升', '成长', '超越', '挑战']
        }

        # 修辞手法模式
        self.rhetorical_patterns = {
            '设问句': [r'.*？$', r'.*\?$', r'为什么.*', r'怎么.*', r'如何.*', r'难道.*'],
            '感叹句': [r'.*！$', r'.*!$', r'太.*了', r'多么.*', r'真的.*'],
            '对比句': ['但是', '然而', '相比', '不同', '相反', '而', '却', 'vs'],
            '排比句': [r'(.+)，(.+)，(.+)', r'(.+)、(.+)、(.+)'],
            '引用句': ['说', '讲', '认为', '觉得', '\u201c', '\u201d', '\u2018', '\u2019']
        }

    def analyze_emotional_psychology(self):
        """1. 情感心理分析"""
        print("\n" + "情感心理深度分析")
        print("=" * 60)

        all_text = ' '.join(self.df['全文'].tolist())

        # 情感倾向分析
        emotion_scores = defaultdict(int)
        for category, words in self.emotion_words.items():
            for word in words:
                emotion_scores[category] += all_text.count(word)

        total_emotion = sum(emotion_scores.values())
        if total_emotion > 0:
            print("情感色彩分布：")
            for emotion, count in emotion_scores.items():
                percentage = (count / total_emotion) * 100
                print(f"   {emotion}：{percentage:.1f}% ({count}次)")

        # 心理状态分析
        print("\n心理状态特征：")
        psych_scores = defaultdict(int)
        for state, words in self.psychological_states.items():
            for word in words:
                psych_scores[state] += all_text.count(word)

        total_psych = sum(psych_scores.values())
        if total_psych > 0:
            for state, count in sorted(psych_scores.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_psych) * 100
                print(f"   {state}：{percentage:.1f}% ({count}次)")

        # 使用SnowNLP进行情感分析
        sentiment_scores = []
        for text in self.df['全文']:
            if len(text.strip()) > 0:
                s = SnowNLP(text)
                sentiment_scores.append(s.sentiments)

        avg_sentiment = 0.5
        if sentiment_scores:
            avg_sentiment = np.mean(sentiment_scores)
            print(f"\n整体情感倾向：{avg_sentiment:.3f}")
            if avg_sentiment > 0.6:
                print("   -> 明显积极乐观，正能量较强")
            elif avg_sentiment > 0.4:
                print("   -> 情感平和，理性表达为主")
            else:
                print("   -> 情感较为深沉，可能偏向批判思考")

        # 情感变化趋势
        self.df['情感分数'] = [SnowNLP(text).sentiments if len(text.strip()) > 0 else 0.5
                            for text in self.df['全文']]

        return {
            'emotion_distribution': emotion_scores,
            'psychological_states': psych_scores,
            'avg_sentiment': avg_sentiment,
            'sentiment_trend': self.df['情感分数'].tolist()
        }

    def analyze_linguistic_style(self):
        """2. 语言风格深度分析"""
        print("\n" + "语言风格深度分析")
        print("=" * 60)

        all_titles = ' '.join(self.df['标题'].tolist())
        all_content = ' '.join(self.df['描述'].tolist())

        # 修辞手法分析
        print("修辞手法使用：")
        rhetorical_usage = defaultdict(int)

        for text in self.df['全文']:
            for technique, patterns in self.rhetorical_patterns.items():
                for pattern in patterns:
                    if isinstance(pattern, str):
                        if pattern in text:
                            rhetorical_usage[technique] += 1
                    else:  # regex pattern
                        if re.search(pattern, text):
                            rhetorical_usage[technique] += 1

        total_posts = len(self.df)
        for technique, count in rhetorical_usage.items():
            percentage = (count / total_posts) * 100
            print(f"   {technique}：{percentage:.1f}% ({count}/{total_posts}篇)")

        # 词性分析
        print("\n词性使用特征：")
        pos_counter = Counter()

        for text in self.df['全文']:
            words = pseg.cut(text)
            for word, pos in words:
                if len(word.strip()) > 1:
                    pos_counter[pos] += 1

        total_words = sum(pos_counter.values())
        pos_map = {'n': '名词', 'v': '动词', 'a': '形容词', 'd': '副词', 'r': '代词', 'c': '连词'}

        for pos_code, pos_name in pos_map.items():
            count = sum(count for pos, count in pos_counter.items() if pos.startswith(pos_code))
            if total_words > 0:
                percentage = (count / total_words) * 100
                print(f"   {pos_name}：{percentage:.1f}%")

        # 语言复杂度分析
        print("\n语言复杂度特征：")

        # 句子长度分析
        sentence_lengths = []
        for text in self.df['描述']:
            sentences = re.split(r'[。！？\n]', text)
            lengths = [len(s.strip()) for s in sentences if len(s.strip()) > 0]
            sentence_lengths.extend(lengths)

        avg_sentence_len = 0
        vocabulary_richness = 0
        if sentence_lengths:
            avg_sentence_len = np.mean(sentence_lengths)
            print(f"   平均句长：{avg_sentence_len:.1f}字")

            # 句长分布
            short_sentences = sum(1 for l in sentence_lengths if l <= 15)
            medium_sentences = sum(1 for l in sentence_lengths if 15 < l <= 30)
            long_sentences = sum(1 for l in sentence_lengths if l > 30)
            total_sentences = len(sentence_lengths)

            print(f"   短句（<=15字）：{short_sentences / total_sentences * 100:.1f}%")
            print(f"   中句（16-30字）：{medium_sentences / total_sentences * 100:.1f}%")
            print(f"   长句（>30字）：{long_sentences / total_sentences * 100:.1f}%")

        # 词汇丰富度
        all_words = jieba.lcut(' '.join(self.df['全文']))
        unique_words = set(word for word in all_words if len(word) > 1)
        total_words_count = len([word for word in all_words if len(word) > 1])

        if total_words_count > 0:
            vocabulary_richness = len(unique_words) / total_words_count
            print(f"   词汇丰富度：{vocabulary_richness:.3f}")
            print(f"   独特词汇：{len(unique_words)}个 / 总词汇：{total_words_count}个")

        return {
            'rhetorical_techniques': dict(rhetorical_usage),
            'pos_distribution': dict(pos_counter),
            'avg_sentence_length': avg_sentence_len,
            'vocabulary_richness': vocabulary_richness
        }

    def analyze_values_worldview(self):
        """3. 价值观与世界观分析"""
        print("\n" + "价值观与世界观分析")
        print("=" * 60)

        all_text = ' '.join(self.df['全文'].tolist())

        # 价值观倾向分析
        print("价值观倾向：")
        value_scores = defaultdict(int)

        for value_type, words in self.value_words.items():
            for word in words:
                value_scores[value_type] += all_text.count(word)

        total_values = sum(value_scores.values())
        if total_values > 0:
            for value, count in sorted(value_scores.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_values) * 100
                print(f"   {value}：{percentage:.1f}% ({count}次)")

        # 关注主题深度分析
        print("\n深层关注主题：")

        # 提取名词短语作为主题
        topics = Counter()
        for text in self.df['全文']:
            words = pseg.cut(text)
            for word, pos in words:
                if pos.startswith('n') and len(word) > 1:
                    topics[word] += 1

        print("   核心关注词（名词）：")
        for topic, count in topics.most_common(15):
            print(f"     {topic}：{count}次")

        # 生活方式标签识别
        lifestyle_keywords = {
            '数字游民': ['远程', '数字游民', '自由职业', '线上', 'remote'],
            '文艺青年': ['艺术', '文学', '电影', '音乐', '展览', '美学'],
            '旅行达人': ['旅行', '旅游', '探索', '发现', '路线', '攻略'],
            '生活美学': ['美好', '精致', '品质', '仪式感', '治愈', '温柔'],
            '职场精英': ['工作', '职场', '效率', '时间管理', '目标', '规划'],
            '社交达人': ['朋友', '聚会', '社交', '分享', '推荐', '安利']
        }

        print("\n生活方式标签：")
        lifestyle_scores = defaultdict(int)
        for lifestyle, keywords in lifestyle_keywords.items():
            for keyword in keywords:
                lifestyle_scores[lifestyle] += all_text.count(keyword)

        total_lifestyle = sum(lifestyle_scores.values())
        if total_lifestyle > 0:
            for lifestyle, count in sorted(lifestyle_scores.items(), key=lambda x: x[1], reverse=True):
                if count > 0:
                    percentage = (count / total_lifestyle) * 100
                    print(f"   {lifestyle}：{percentage:.1f}% ({count}次)")

        return {
            'value_orientation': dict(value_scores),
            'core_topics': topics.most_common(15),
            'lifestyle_labels': dict(lifestyle_scores)
        }

    def analyze_content_strategy(self):
        """4. 内容策略分析"""
        print("\n" + "内容策略深度分析")
        print("=" * 60)

        # 互动策略分析
        print("互动策略模式：")

        # 计算互动率
        self.df['总互动'] = (self.df['点赞数量'] + self.df['收藏数量'] +
                           self.df['评论数量'] + self.df['分享数量'])

        # 按互动量分类内容
        high_engagement = self.df[self.df['总互动'] > self.df['总互动'].quantile(0.8)]
        low_engagement = self.df[self.df['总互动'] < self.df['总互动'].quantile(0.2)]

        high_word_freq = Counter()
        print(f"   高互动内容特征分析（Top 20%）：")
        if len(high_engagement) > 0:
            # 分析高互动内容的标题特征
            high_titles = ' '.join(high_engagement['标题'].tolist())
            high_words = jieba.lcut(high_titles)
            high_word_freq = Counter([w for w in high_words if len(w) > 1])

            print("     高互动标题关键词：")
            for word, count in high_word_freq.most_common(8):
                print(f"       {word}：{count}次")

        # 内容类型表现分析
        print("\n内容类型表现：")
        type_performance = self.df.groupby('笔记类型').agg({
            '点赞数量': 'mean',
            '收藏数量': 'mean',
            '评论数量': 'mean',
            '总互动': 'mean'
        }).round(1)

        for content_type in type_performance.index:
            print(f"   {content_type}：")
            print(f"     平均点赞：{type_performance.loc[content_type, '点赞数量']}")
            print(f"     平均收藏：{type_performance.loc[content_type, '收藏数量']}")
            print(f"     平均评论：{type_performance.loc[content_type, '评论数量']}")
            print(f"     平均总互动：{type_performance.loc[content_type, '总互动']}")

        # 发布策略分析
        print("\n发布策略分析：")

        # 时间与互动关系
        self.df['发布小时'] = pd.to_datetime(self.df['上传时间']).dt.hour
        hour_performance = self.df.groupby('发布小时')['总互动'].mean().sort_values(ascending=False)

        print("   最佳发布时间段（按平均互动排序）：")
        for hour, avg_interaction in hour_performance.head(5).items():
            print(f"     {hour:02d}:00 - 平均互动：{avg_interaction:.1f}")

        # 内容长度与互动关系
        self.df['内容长度'] = self.df['描述'].str.len()
        length_bins = pd.qcut(self.df['内容长度'], q=3, labels=['短', '中', '长'], duplicates='drop')
        length_performance = self.df.groupby(length_bins, observed=True)['总互动'].mean()

        print("\n内容长度表现：")
        for length_type, avg_interaction in length_performance.items():
            print(f"   {length_type}篇幅：平均互动 {avg_interaction:.1f}")

        return {
            'high_engagement_keywords': high_word_freq.most_common(10) if len(high_engagement) > 0 else [],
            'content_type_performance': type_performance.to_dict(),
            'optimal_posting_hours': hour_performance.head(5).to_dict(),
            'length_performance': length_performance.to_dict()
        }

    def analyze_personality_traits(self):
        """5. 社交人格分析"""
        print("\n" + "社交人格深度分析")
        print("=" * 60)

        # 自我表达模式
        print("自我表达模式：")

        # 第一人称使用频率
        first_person_words = ['我', '我的', '我们', '咱们', '自己']
        all_text = ' '.join(self.df['全文'].tolist())

        first_person_count = sum(all_text.count(word) for word in first_person_words)
        total_chars = len(all_text)
        first_person_rate = (first_person_count / total_chars * 1000) if total_chars > 0 else 0

        print(f"   第一人称使用密度：{first_person_rate:.1f}\u2030")
        if first_person_rate > 20:
            print("   -> 高度个人化表达，自我意识强烈")
        elif first_person_rate > 10:
            print("   -> 适度个人化表达，平衡自我与他人")
        else:
            print("   -> 客观化表达为主，注重事实陈述")

        # 情感表达强度
        emotion_intensity_words = ['太', '非常', '特别', '超级', '极其', '相当', '十分', '很', '真的']
        intensity_count = sum(all_text.count(word) for word in emotion_intensity_words)
        intensity_rate = (intensity_count / total_chars * 1000) if total_chars > 0 else 0

        print(f"\n情感表达强度：{intensity_rate:.1f}\u2030")
        if intensity_rate > 15:
            print("   -> 情感表达强烈，富有感染力")
        elif intensity_rate > 8:
            print("   -> 情感表达适中，真实自然")
        else:
            print("   -> 情感表达内敛，理性克制")

        # 社交倾向分析
        social_words = {
            '外向型': ['分享', '推荐', '安利', '告诉', '大家', '朋友们', '小伙伴'],
            '内向型': ['独自', '一个人', '自己', '安静', '思考', '内心', '感受'],
            '互动型': ['评论', '私信', '留言', '讨论', '交流', '聊天', '问我'],
            '独立型': ['自己', '独立', '个人', '单独', '自主', '决定', '选择']
        }

        print("\n社交人格倾向：")
        social_scores = defaultdict(int)
        for social_type, words in social_words.items():
            for word in words:
                social_scores[social_type] += all_text.count(word)

        total_social = sum(social_scores.values())
        if total_social > 0:
            for social_type, count in sorted(social_scores.items(), key=lambda x: x[1], reverse=True):
                percentage = (count / total_social) * 100
                print(f"   {social_type}：{percentage:.1f}% ({count}次)")

        # 专业度分析
        professional_indicators = ['分析', '研究', '数据', '报告', '调研', '专业', '经验', '建议']
        professional_count = sum(all_text.count(word) for word in professional_indicators)
        professional_rate = (professional_count / total_chars * 1000) if total_chars > 0 else 0

        print(f"\n内容专业度：{professional_rate:.1f}\u2030")
        if professional_rate > 5:
            print("   -> 专业性较强，注重知识分享")
        else:
            print("   -> 生活化表达为主，注重情感共鸣")

        return {
            'first_person_rate': first_person_rate,
            'emotion_intensity': intensity_rate,
            'social_tendencies': dict(social_scores),
            'professional_level': professional_rate
        }

    def generate_deep_insights(self):
        """6. 综合深度洞察"""
        print("\n" + "综合深度洞察与模仿指南")
        print("=" * 60)

        # 执行所有分析
        emotional_analysis = self.analyze_emotional_psychology()
        linguistic_analysis = self.analyze_linguistic_style()
        values_analysis = self.analyze_values_worldview()
        strategy_analysis = self.analyze_content_strategy()
        personality_analysis = self.analyze_personality_traits()

        # 生成人格画像
        print("深度人格画像：")

        user_name = self.df['昵称'].iloc[0]

        # 情感特征
        avg_sentiment = emotional_analysis['avg_sentiment']
        if avg_sentiment > 0.6:
            emotional_trait = "乐观积极，正能量充沛"
        elif avg_sentiment > 0.4:
            emotional_trait = "情感平和，理性客观"
        else:
            emotional_trait = "深思内敛，富有批判性"

        # 表达风格
        vocab_richness = linguistic_analysis['vocabulary_richness']
        if vocab_richness > 0.3:
            expression_style = "词汇丰富，表达多样化"
        elif vocab_richness > 0.2:
            expression_style = "表达自然，词汇适中"
        else:
            expression_style = "表达简洁，言简意赅"

        # 价值取向
        top_value = max(values_analysis['value_orientation'].items(), key=lambda x: x[1])[0] if values_analysis['value_orientation'] else "个人主义"

        # 社交特征
        top_social = max(personality_analysis['social_tendencies'].items(), key=lambda x: x[1])[0] if personality_analysis['social_tendencies'] else "平衡型"

        profile = f"""
【{user_name}】深度人格画像：

心理特征：{emotional_trait}
表达风格：{expression_style}
价值取向：{top_value}为主
社交特征：{top_social}
专业程度：{'高专业度内容创作者' if personality_analysis['professional_level'] > 5 else '生活化内容分享者'}

核心特质：
- 情感表达{'强烈' if personality_analysis['emotion_intensity'] > 15 else '适中' if personality_analysis['emotion_intensity'] > 8 else '内敛'}
- 自我意识{'强烈' if personality_analysis['first_person_rate'] > 20 else '适中' if personality_analysis['first_person_rate'] > 10 else '客观'}
- 内容{'专业性较强' if personality_analysis['professional_level'] > 5 else '生活化为主'}
        """

        print(profile)

        # 深度模仿策略
        print("\n深度模仿策略指南：")

        # 情感层面
        print("\n1. 情感表达层面：")
        if avg_sentiment > 0.6:
            print("   - 保持积极乐观的基调")
            print("   - 多使用正向词汇和表达")
            print("   - 传递正能量和希望")
        else:
            print("   - 采用理性思辨的态度")
            print("   - 深度分析和批判思考")
            print("   - 平衡情感与理性")

        # 语言层面
        print("\n2. 语言表达层面：")
        rhetorical_techniques = linguistic_analysis['rhetorical_techniques']
        top_techniques = sorted(rhetorical_techniques.items(), key=lambda x: x[1], reverse=True)[:3]
        for technique, count in top_techniques:
            print(f"   - 多使用{technique}（使用率{count / len(self.df) * 100:.1f}%）")

        print(f"   - 控制句长在{linguistic_analysis['avg_sentence_length']:.0f}字左右")
        print(f"   - 保持词汇丰富度在{vocab_richness:.2f}水平")

        # 价值观层面
        print("\n3. 价值观表达层面：")
        for value, score in sorted(values_analysis['value_orientation'].items(), key=lambda x: x[1], reverse=True)[:3]:
            if score > 0:
                print(f"   - 体现{value}的价值倾向")

        # 内容策略层面
        print("\n4. 内容策略层面：")
        if strategy_analysis['high_engagement_keywords']:
            print("   高互动关键词：")
            for word, count in strategy_analysis['high_engagement_keywords'][:5]:
                print(f"     - {word}")

        optimal_hours = list(strategy_analysis['optimal_posting_hours'].keys())[:3]
        print(f"   最佳发布时间：{optimal_hours}")

        # 人格表现层面
        print("\n5. 人格表现层面：")
        print(f"   第一人称使用频率：{personality_analysis['first_person_rate']:.1f}\u2030")
        print(f"   情感强度表达：{personality_analysis['emotion_intensity']:.1f}\u2030")
        print(f"   专业度水平：{personality_analysis['professional_level']:.1f}\u2030")

        # 生成最终模板 — 输出到 crawl_output/
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        template_path = OUTPUT_DIR / f"deep_style_template_{self.df['用户id'].iloc[0]}.json"
        deep_template = {
            'user_profile': profile,
            'emotional_analysis': emotional_analysis,
            'linguistic_analysis': linguistic_analysis,
            'values_analysis': values_analysis,
            'strategy_analysis': strategy_analysis,
            'personality_analysis': personality_analysis,
            'generation_time': datetime.now().isoformat()
        }

        with open(template_path, 'w', encoding='utf-8') as f:
            json.dump(deep_template, f, ensure_ascii=False, indent=2, default=str)

        print(f"\n深度分析报告已保存：{template_path}")

        return deep_template


def main():
    """主函数"""
    print("小红书深度内容分析工具")
    print("基于心理学、语言学、传播学的多维度深度解析")
    print("=" * 60)

    if len(sys.argv) > 1:
        excel_path = sys.argv[1]
    else:
        excel_path = "crawl_output/notes.xlsx"

    try:
        analyzer = DeepContentAnalyzer(excel_path)
        deep_insights = analyzer.generate_deep_insights()

        print("\n深度分析完成！")
        print("现在你拥有了从心理、语言、价值观等多维度的深度洞察")
        print("可以基于这些分析进行更精准的风格模仿了！")

    except Exception as e:
        print(f"分析过程中出现错误：{e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
