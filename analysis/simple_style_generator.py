#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化版小红书风格模仿生成器
基于深度分析结果，快速生成符合目标用户风格的笔记内容
"""

import json
import random


class SimpleStyleGenerator:
    def __init__(self):
        """基于早见Hayami的深度分析结果初始化"""

        # 基于分析结果的风格DNA
        self.style_profile = {
            '情感基调': '积极正向但表达内敛',
            '价值取向': '集体主义导向',
            '社交特征': '独立型内向',
            '表达特点': '词汇丰富，善用对比和引用',
            '核心主题': ['巴厘岛', '上海', '柏林', '数字游民', '播客', '女性', '旅行']
        }

        # 标题模板库
        self.title_templates = [
            # 地点类型
            "{地点}｜{感受体验}",
            "{地点}｜{发现}",
            "{地点}的{时光}，{感悟}",

            # 思考类型
            "{思考话题}，{个人观点}",
            "关于{生活话题}的思考",
            "{现象}背后的{深层思考}",

            # 推荐类型
            "{推荐类型}推荐｜{推荐理由}",
            "私藏{内容类型}分享",
            "{数量}个{类型}，{价值描述}"
        ]

        # 内容结构模板
        self.content_structures = {
            '旅行体验': [
                "{地点描述}",
                "{个人体验}",
                "{深层思考}",
                "{实用信息}",
                "#{相关标签}"
            ],
            '生活思考': [
                "{现象观察}",
                "{个人思考}",
                "{价值讨论}",
                "{生活感悟}",
                "#{话题标签}"
            ],
            '推荐分享': [
                "{推荐内容}",
                "{个人评价}",
                "{适用人群}",
                "{获取方式}",
                "#{推荐标签}"
            ]
        }

        # 词汇库
        self.vocabulary = {
            '地点': ['巴厘岛', '上海', '柏林', '欧洲', '德国'],
            '感受': ['神性的', '意外的', '治愈的', '深刻的', '美好的'],
            '体验': ['从未见过如此神性的大树', '让我重新思考生活', '找到了内心的平静'],
            '发现': ['隐藏的宝藏', '不一样的文化', '生活的本质'],
            '感悟': ['重新定义了自由', '原来生活可以这样', '这就是我想要的'],
            '思考词': ['思考', '发现', '意识到', '理解', '感悟'],
            '连接词': ['但是', '然而', '不过', '其实'],
            '程度词': ['比较', '还挺', '有点'],  # 内敛表达
            '推荐类型': ['播客', '书籍', '民宿', '应用'],
            '标签': ['#巴厘岛', '#柏林', '#数字游民', '#播客推荐', '#女性话题', '#旅行', '#深度思考']
        }

        print("简化版风格生成器初始化完成")
        print(f"风格特征：{self.style_profile}")

    def generate_title(self, theme=None):
        """生成标题"""
        template = random.choice(self.title_templates)

        # 根据模板类型填充内容
        if '地点' in template:
            地点 = random.choice(self.vocabulary['地点'])
            感受体验 = random.choice(self.vocabulary['体验'])
            发现 = random.choice(self.vocabulary['发现'])
            时光 = random.choice(['旅居时光', '美好时光', '独处时光'])
            感悟 = random.choice(self.vocabulary['感悟'])

            title = template.format(地点=地点, 感受体验=感受体验, 发现=发现, 时光=时光, 感悟=感悟)

        elif '思考' in template or '话题' in template:
            if theme:
                思考话题 = theme
            else:
                思考话题 = random.choice(['数字游民的孤独与自由', '现代女性的独立思考', '远程工作的意义'])
            个人观点 = random.choice(['我的理解', '可能和大家想的不一样', '这是我的感受'])
            生活话题 = random.choice(['独立生活', '人际关系', '职业选择'])
            现象 = random.choice(['社交媒体的完美生活', '年轻人的焦虑', '远程工作的流行'])
            深层思考 = random.choice(['真实困境', '时代变迁', '价值观转变'])

            title = template.format(思考话题=思考话题, 个人观点=个人观点, 生活话题=生活话题, 现象=现象, 深层思考=深层思考)

        else:  # 推荐类型
            推荐类型 = random.choice(self.vocabulary['推荐类型'])
            推荐理由 = random.choice(['陪我度过孤独夜晚', '改变思维方式', '让生活更有仪式感'])
            内容类型 = random.choice(['播客', '好物', '书单'])
            数量 = random.choice(['5', '7', '10'])
            类型 = random.choice(['播客', '书籍', '民宿'])
            价值描述 = random.choice(['值得收藏', '改变生活', '治愈心灵'])

            title = template.format(推荐类型=推荐类型, 推荐理由=推荐理由, 内容类型=内容类型,
                                    数量=数量, 类型=类型, 价值描述=价值描述)

        # 25%概率添加emoji
        if random.random() < 0.25:
            emojis = ['\u2728', '\U0001f31f', '\U0001f4ab', '\U0001f319', '\U0001f338']
            title += random.choice(emojis)

        return title

    def generate_content(self, title):
        """生成正文内容"""

        # 根据标题判断内容类型
        if any(place in title for place in self.vocabulary['地点']):
            content_type = '旅行体验'
        elif any(word in title for word in ['思考', '话题', '观点']):
            content_type = '生活思考'
        else:
            content_type = '推荐分享'

        structure = self.content_structures[content_type]
        content_parts = []

        for section in structure:
            if '地点描述' in section:
                地点描述 = "这个小村落远离了都市的喧嚣，保持着原始的美好。站在这里，我突然理解了什么叫做\"生活的本质\"。"
                content_parts.append(地点描述)

            elif '个人体验' in section:
                个人体验 = "今天骑了40公里的摩托，虽然疲惫，但内心前所未有的自由。\n\n这种体验让我重新思考了什么是勇气。"
                content_parts.append(个人体验)

            elif '深层思考' in section:
                深层思考 = "但是仔细想想，我们总是在寻找外在的认同，却忘了倾听内心的声音。"
                content_parts.append(深层思考)

            elif '实用信息' in section:
                实用信息 = "位置：需要骑摩托大概40分钟，建议早上出发\n费用：门票免费，但建议准备小费"
                content_parts.append(实用信息)

            elif '现象观察' in section:
                现象观察 = "最近发现身边很多朋友都在讨论'内耗'这个话题。"
                content_parts.append(现象观察)

            elif '个人思考' in section:
                个人思考 = "我开始思考，是不是我们对'成功'的定义太狭隘了？"
                content_parts.append(个人思考)

            elif '价值讨论' in section:
                价值讨论 = "什么是真正的独立？是经济上的自主，还是精神上的自由？"
                content_parts.append(价值讨论)

            elif '生活感悟' in section:
                生活感悟 = "生活没有标准答案，但有属于自己的解法。"
                content_parts.append(生活感悟)

            elif '推荐内容' in section:
                推荐内容 = "这期播客《内向者的力量》真的让我重新认识了自己。"
                content_parts.append(推荐内容)

            elif '个人评价' in section:
                个人评价 = "作为一个内向的人，这个内容真的比较治愈。给我很多启发。"
                content_parts.append(个人评价)

            elif '适用人群' in section:
                适用人群 = "适合：正在思考人生方向的朋友"
                content_parts.append(适用人群)

            elif '获取方式' in section:
                获取方式 = "可以在小宇宙、喜马拉雅等平台搜索"
                content_parts.append(获取方式)

            elif '标签' in section:
                标签 = ' '.join(random.sample(self.vocabulary['标签'], 3))
                content_parts.append(标签)

        full_content = '\n\n'.join(content_parts)

        # 应用风格特征
        full_content = self.apply_style_features(full_content)

        return full_content

    def apply_style_features(self, content):
        """应用早见Hayami的风格特征"""

        # 60%概率添加对比句式
        if random.random() < 0.6:
            contrast_words = random.choice(self.vocabulary['连接词'])
            if contrast_words not in content:
                sentences = content.split('\u3002')
                if len(sentences) > 1:
                    insert_pos = len(sentences) // 2
                    sentences[insert_pos] = sentences[insert_pos] + f'\u3002{contrast_words}'
                    content = '\u3002'.join(sentences)

        # 确保情感表达内敛（替换强烈词汇）
        intense_words = ['非常', '特别', '超级', '极其']
        for word in intense_words:
            if word in content:
                mild_word = random.choice(self.vocabulary['程度词'])
                content = content.replace(word, mild_word, 1)

        return content

    def generate_complete_post(self, theme=None):
        """生成完整笔记"""
        print("\n生成风格化笔记")
        print("=" * 40)

        title = self.generate_title(theme)
        content = self.generate_content(title)

        print(f"标题：{title}")
        print(f"\n正文：\n{content}")

        # 简单的风格符合度评估
        score = self.evaluate_style(title, content)
        print(f"\n风格符合度：{score:.1f}%")

        return {
            'title': title,
            'content': content,
            'style_score': score
        }

    def evaluate_style(self, title, content):
        """评估风格符合度"""
        score = 100.0
        full_text = title + ' ' + content

        # 检查标题长度
        if abs(len(title) - 17) > 10:
            score -= 10

        # 检查核心主题词
        topic_found = any(topic in full_text for topic in self.style_profile['核心主题'])
        if not topic_found:
            score -= 20

        # 检查对比句式
        contrast_found = any(word in full_text for word in self.vocabulary['连接词'])
        if not contrast_found:
            score -= 15

        # 检查情感词汇
        emotion_found = any(word in full_text for word in self.vocabulary['感受'])
        if not emotion_found:
            score -= 15

        return max(0, score)


def main():
    """演示生成器功能"""
    print("小红书风格模仿生成器 - 简化版")
    print("基于早见Hayami深度分析的智能生成")
    print("=" * 50)

    generator = SimpleStyleGenerator()

    # 生成示例
    themes = [
        "欧洲旅居生活",
        "数字游民的思考",
        "播客推荐",
        None,  # 随机主题
        None   # 随机主题
    ]

    for i, theme in enumerate(themes, 1):
        print(f"\n示例 {i} - 主题：{theme or '随机生成'}")
        post = generator.generate_complete_post(theme)
        print("\n" + "-" * 40)

    print("\n生成完成！")
    print("现在你可以基于这些模板创作符合早见Hayami风格的内容了！")


if __name__ == "__main__":
    main()
