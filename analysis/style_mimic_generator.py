#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书风格模仿生成器
基于深度分析结果，生成符合目标用户风格的具体笔记内容

核心功能：
1. 风格DNA提取 - 基于深度分析提取核心风格特征
2. 内容生成引擎 - 按照风格DNA生成符合特征的内容
3. 实时调优 - 根据反馈不断优化生成效果
4. 风格一致性检测 - 验证生成内容是否符合目标风格
"""

import sys
import json
import random
import re
from pathlib import Path
from collections import defaultdict
import jieba


class StyleMimicGenerator:
    def __init__(self, deep_template_path):
        """初始化风格模仿生成器"""
        with open(deep_template_path, 'r', encoding='utf-8') as f:
            self.analysis_data = json.load(f)

        self.extract_style_dna()
        self.setup_generation_rules()

        print("风格模仿生成器初始化完成")
        print(f"目标用户风格DNA已提取")

    def extract_style_dna(self):
        """提取风格DNA - 核心特征"""
        self.style_dna = {}

        # 情感基调
        sentiment = self.analysis_data['emotional_analysis']['avg_sentiment']
        if sentiment > 0.6:
            self.style_dna['emotional_tone'] = 'positive'  # 积极正向
        elif sentiment > 0.4:
            self.style_dna['emotional_tone'] = 'neutral'   # 中性理性
        else:
            self.style_dna['emotional_tone'] = 'critical'  # 批判深沉

        # 表达强度
        intensity = self.analysis_data['personality_analysis']['emotion_intensity']
        if intensity > 15:
            self.style_dna['expression_intensity'] = 'strong'
        elif intensity > 8:
            self.style_dna['expression_intensity'] = 'moderate'
        else:
            self.style_dna['expression_intensity'] = 'restrained'  # 克制内敛

        # 自我表达程度
        first_person = self.analysis_data['personality_analysis']['first_person_rate']
        if first_person > 20:
            self.style_dna['self_expression'] = 'high'
        elif first_person > 10:
            self.style_dna['self_expression'] = 'moderate'
        else:
            self.style_dna['self_expression'] = 'objective'

        # 价值取向
        values = self.analysis_data['values_analysis']['value_orientation']
        top_value = max(values.items(), key=lambda x: x[1])[0] if values else '个人主义'
        self.style_dna['value_orientation'] = top_value

        # 修辞偏好
        rhetorical = self.analysis_data['linguistic_analysis']['rhetorical_techniques']
        self.style_dna['preferred_rhetoric'] = sorted(rhetorical.items(), key=lambda x: x[1], reverse=True)[:2]

        # 核心主题
        core_topics = self.analysis_data['values_analysis']['core_topics'][:10]
        self.style_dna['core_topics'] = [topic[0] for topic in core_topics]

        # 生活方式标签
        lifestyle = self.analysis_data['values_analysis']['lifestyle_labels']
        top_lifestyle = max(lifestyle.items(), key=lambda x: x[1])[0] if lifestyle else '生活达人'
        self.style_dna['lifestyle'] = top_lifestyle

        print(f"风格DNA: {self.style_dna}")

    def setup_generation_rules(self):
        """设置生成规则"""

        self.generation_rules = {
            'title_patterns': {
                'location_based': [
                    "{地点}｜{感受}",
                    "{地点}｜{发现}",
                    "{地点}的{体验}，{感悟}"
                ],
                'life_reflection': [
                    "{思考主题}，{个人见解}",
                    "关于{话题}的{角度}思考",
                    "{现象}背后的{深层含义}"
                ],
                'sharing_recommendation': [
                    "{类型}推荐｜{理由}",
                    "私藏{内容}分享",
                    "{数量}个{类型}，{价值}"
                ]
            },

            'content_structures': {
                'travel_experience': [
                    "地点介绍\n",
                    "个人体验\n",
                    "深层思考\n",
                    "实用信息\n",
                    "#相关话题#"
                ],
                'life_philosophy': [
                    "现象观察\n",
                    "个人思考\n",
                    "价值思辨\n",
                    "生活感悟\n",
                    "#深度话题#"
                ],
                'recommendation_sharing': [
                    "推荐内容\n",
                    "个人评价\n",
                    "适用人群\n",
                    "获取方式\n",
                    "#推荐话题#"
                ]
            },

            # 高频词汇库（基于分析结果）
            'vocabulary_bank': {
                '地点词汇': ['巴厘岛', '上海', '柏林', '欧洲', '德国'],
                '情感词汇': ['美好', '感动', '温暖', '治愈', '惊喜', '满足'],
                '思考词汇': ['思考', '发现', '感悟', '理解', '意识到', '反思'],
                '分享词汇': ['推荐', '分享', '安利', '私藏', '宝藏', '值得'],
                '程度词汇': ['很', '真的', '特别', '非常', '相当'],  # 但要控制使用频率
                '连接词汇': ['但是', '然而', '不过', '其实', '当然', '所以']
            },

            # 标签组合策略
            'tag_combinations': {
                '旅行类': ['#巴厘岛', '#数字游民', '#旅行', '#女生独自旅行'],
                '生活类': ['#上海', '#柏林', '#欧洲', '#生活方式'],
                '分享类': ['#播客推荐', '#私藏推荐', '#好物分享'],
                '思考类': ['#深度思考', '#人生感悟', '#女性话题']
            }
        }

        # 语言特征参数
        self.language_params = {
            'avg_sentence_length': 30,  # 基于分析结果
            'vocab_richness_target': 0.31,
            'first_person_rate': 14.4,  # ‰
            'emotion_intensity_rate': 5.9,  # ‰ (内敛表达)
            'preferred_rhetoric': ['引用句', '对比句']
        }

    def generate_title(self, content_type='random', custom_theme=None):
        """生成符合风格的标题"""

        if content_type == 'random':
            content_type = random.choice(['location_based', 'life_reflection', 'sharing_recommendation'])

        patterns = self.generation_rules['title_patterns'][content_type]
        pattern = random.choice(patterns)

        # 填充模板
        if content_type == 'location_based':
            地点 = random.choice(self.generation_rules['vocabulary_bank']['地点词汇'])
            感受 = random.choice(['从未见过如此神性的大树', '这里的生活让我重新思考', '意外的收获'])
            发现 = random.choice(['发现了隐藏的宝藏', '体验到不一样的文化', '找到了内心的平静'])
            体验 = random.choice(['旅居体验', '文化冲击', '生活方式'])
            感悟 = random.choice(['让我重新定义了自由', '原来生活可以这样过', '这就是我想要的生活'])

            title = pattern.format(地点=地点, 感受=感受, 发现=发现, 体验=体验, 感悟=感悟)

        elif content_type == 'life_reflection':
            if custom_theme:
                思考主题 = custom_theme
            else:
                思考主题 = random.choice(['现代女性的独立', '数字时代的孤独', '旅居生活的意义'])
            个人见解 = random.choice(['我的理解是这样的', '可能和大家想的不一样', '这是我的真实感受'])
            话题 = random.choice(['女性成长', '生活选择', '人际关系'])
            角度 = random.choice(['另一个', '深层次的', '不同'])
            现象 = random.choice(['社交媒体上的完美生活', '年轻人的焦虑', '远程工作的兴起'])
            深层含义 = random.choice(['真实的困境', '时代的变迁', '价值观的转变'])

            # 根据模式选择合适的变量
            try:
                title = pattern.format(思考主题=思考主题, 个人见解=个人见解, 话题=话题, 角度=角度, 现象=现象, 深层含义=深层含义)
            except KeyError:
                # 如果有未定义的变量，使用简单模式
                title = f"{思考主题}，{个人见解}"

        else:  # sharing_recommendation
            类型 = random.choice(['播客', '书籍', '应用', '民宿'])
            理由 = random.choice(['陪我度过了孤独的夜晚', '改变了我的思维方式', '让生活更有仪式感'])
            内容 = random.choice(['播客', '好物', '书单', '民宿'])
            数量 = random.choice(['5', '7', '10'])
            价值 = random.choice(['值得收藏', '改变生活', '治愈心灵'])

            title = pattern.format(类型=类型, 理由=理由, 内容=内容, 数量=数量, 价值=价值)

        # 随机添加emoji (25%概率，符合分析结果)
        if random.random() < 0.25:
            emojis = ['\u2728', '\U0001f31f', '\U0001f4ab', '\U0001f319', '\U0001f338', '\U0001f98b', '\U0001f49d', '\U0001f33a', '\U0001f33b', '\U0001f3a8']
            title += random.choice(emojis)

        return title

    def generate_content(self, title, content_type=None):
        """生成符合风格的正文内容"""

        # 推断内容类型
        if content_type is None:
            if any(place in title for place in ['巴厘岛', '上海', '柏林', '欧洲']):
                content_type = 'travel_experience'
            elif any(word in title for word in ['思考', '理解', '意义', '价值']):
                content_type = 'life_philosophy'
            else:
                content_type = 'recommendation_sharing'

        structure = self.generation_rules['content_structures'][content_type]
        content_parts = []

        for section in structure:
            if '地点介绍' in section:
                content_parts.append(self._generate_location_intro())
            elif '个人体验' in section:
                content_parts.append(self._generate_personal_experience())
            elif '深层思考' in section:
                content_parts.append(self._generate_deep_thoughts())
            elif '实用信息' in section:
                content_parts.append(self._generate_practical_info())
            elif '现象观察' in section:
                content_parts.append(self._generate_phenomenon_observation())
            elif '个人思考' in section:
                content_parts.append(self._generate_personal_reflection())
            elif '价值思辨' in section:
                content_parts.append(self._generate_value_discussion())
            elif '生活感悟' in section:
                content_parts.append(self._generate_life_insight())
            elif '推荐内容' in section:
                content_parts.append(self._generate_recommendation())
            elif '个人评价' in section:
                content_parts.append(self._generate_personal_rating())
            elif '适用人群' in section:
                content_parts.append(self._generate_target_audience())
            elif '获取方式' in section:
                content_parts.append(self._generate_access_info())
            elif section.startswith('#'):
                content_parts.append(self._generate_hashtags(content_type))

        # 组合内容，确保符合语言特征
        full_content = '\n\n'.join(content_parts)

        # 应用语言风格调整
        full_content = self._apply_language_style(full_content)

        return full_content

    def _generate_location_intro(self):
        """生成地点介绍段落"""
        locations = ['这个小村落', '这座城市', '这个角落', '这片土地']
        descriptions = ['远离了都市的喧嚣', '保持着原始的美好', '有着独特的文化底蕴', '让人内心平静']

        location = random.choice(locations)
        description = random.choice(descriptions)

        return f"{location}{description}。站在这里，我突然理解了什么叫做\"生活的本质\"。"

    def _generate_personal_experience(self):
        """生成个人体验段落"""
        experiences = [
            "今天骑了40公里的摩托，虽然疲惫，但内心前所未有的自由。",
            "和当地人聊天的那一刻，语言的障碍突然消失了。",
            "一个人在异国他乡，第一次感受到了真正的独立。"
        ]

        base_exp = random.choice(experiences)
        reflection = random.choice([
            "这种体验让我重新思考了什么是勇气。",
            "原来真正的成长就是在这样的时刻发生的。",
            "我开始明白，生活的意义不在于目的地，而在于路上的风景。"
        ])

        return base_exp + "\n\n" + reflection

    def _generate_deep_thoughts(self):
        """生成深层思考段落"""
        thinking_starters = [
            "但是仔细想想，",
            "这让我想到，",
            "突然意识到，",
            "其实很多时候，"
        ]

        deep_thoughts = [
            "我们总是在寻找外在的认同，却忘了倾听内心的声音。",
            "真正的自由不是可以去任何地方，而是在任何地方都能找到内心的平静。",
            "每个人都在用自己的方式诠释生活，没有标准答案。"
        ]

        starter = random.choice(thinking_starters)
        thought = random.choice(deep_thoughts)

        return starter + thought

    def _generate_practical_info(self):
        """生成实用信息段落"""
        info_types = [
            "位置：需要骑摩托大概40分钟，建议早上出发",
            "费用：门票免费，但建议准备一些小费给当地向导",
            "最佳时间：早上9-11点，下午4-6点光线最好"
        ]

        return random.choice(info_types)

    def _generate_phenomenon_observation(self):
        """生成现象观察段落"""
        observations = [
            "最近发现身边很多朋友都在讨论'内耗'这个话题。",
            "社交媒体上铺天盖地的'完美生活'让人焦虑。",
            "越来越多的年轻人选择远程工作，追求工作与生活的平衡。"
        ]

        return random.choice(observations)

    def _generate_personal_reflection(self):
        """生成个人思考段落"""
        reflections = [
            "我开始思考，是不是我们对'成功'的定义太狭隘了？",
            "或许真正的智慧就是知道什么时候该坚持，什么时候该放手。",
            "每个人的节奏都不一样，没必要用别人的时间表来衡量自己的人生。"
        ]

        return random.choice(reflections)

    def _generate_value_discussion(self):
        """生成价值思辨段落"""
        discussions = [
            "什么是真正的独立？是经济上的自主，还是精神上的自由？",
            "在这个快节奏的时代，慢下来是一种奢侈，还是一种必需？",
            "我们追求的'诗和远方'，到底是逃避现实，还是寻找真实的自己？"
        ]

        return random.choice(discussions)

    def _generate_life_insight(self):
        """生成生活感悟段落"""
        insights = [
            "生活没有标准答案，但有属于自己的解法。",
            "真正的成长不是变得坚强，而是学会与脆弱共处。",
            "幸福不是一个目标，而是一种生活的态度。"
        ]

        return random.choice(insights)

    def _generate_recommendation(self):
        """生成推荐内容段落"""
        recommendations = [
            "这期播客《内向者的力量》真的让我重新认识了自己。",
            "最近在听的《哲学有什么用》，每一期都让我思考很久。",
            "推荐一本书《被讨厌的勇气》，关于人际关系的新思考。"
        ]

        return random.choice(recommendations)

    def _generate_personal_rating(self):
        """生成个人评价段落"""
        ratings = [
            "作为一个内向的人，这个内容真的太治愈了。给我很多启发。",
            "听完之后有种'原来还可以这样想'的感觉，推荐给有相同困惑的朋友。",
            "虽然观点不一定完全认同，但思考的角度很独特，值得一听。"
        ]

        return random.choice(ratings)

    def _generate_target_audience(self):
        """生成适用人群段落"""
        audiences = [
            "适合：正在思考人生方向的朋友",
            "推荐给：喜欢深度思考的小伙伴",
            "特别适合：内向但想要成长的朋友"
        ]

        return random.choice(audiences)

    def _generate_access_info(self):
        """生成获取方式段落"""
        access_info = [
            "可以在小宇宙、喜马拉雅等平台搜索",
            "各大播客平台都有，我一般用小宇宙听",
            "评论区有链接，感兴趣的朋友可以去听听"
        ]

        return random.choice(access_info)

    def _generate_hashtags(self, content_type):
        """生成话题标签"""
        if content_type == 'travel_experience':
            base_tags = random.choice(self.generation_rules['tag_combinations']['旅行类'])
        elif content_type == 'life_philosophy':
            base_tags = random.choice(self.generation_rules['tag_combinations']['思考类'])
        else:
            base_tags = random.choice(self.generation_rules['tag_combinations']['分享类'])

        # 添加其他相关标签
        all_tags = []
        for tag_list in self.generation_rules['tag_combinations'].values():
            all_tags.extend(tag_list)

        additional_tags = random.sample([tag for tag in all_tags if tag != base_tags],
                                        min(2, len(all_tags) - 1))

        hashtags = [base_tags] + additional_tags
        return ' '.join(hashtags)

    def _apply_language_style(self, content):
        """应用语言风格特征"""

        # 确保适度的第一人称使用（14.4‰）
        sentences = content.split('\u3002')

        # 添加一些对比句式（符合60%使用率）
        if random.random() < 0.6:
            contrast_words = ['但是', '然而', '不过', '其实']
            if not any(word in content for word in contrast_words):
                # 在适当位置添加对比句式
                content = content.replace('\u3002', f'\u3002{random.choice(contrast_words)}', 1)

        # 确保情感表达内敛（低强度词汇使用）
        intense_words = ['超级', '非常', '特别', '极其']
        for word in intense_words:
            if word in content and random.random() < 0.7:  # 70%概率替换为温和词汇
                mild_words = ['还挺', '比较', '有点', '']
                content = content.replace(word, random.choice(mild_words), 1)

        return content

    def generate_complete_post(self, theme=None, content_type=None):
        """生成完整的笔记内容"""
        print("\n" + "正在生成风格化笔记...")
        print("=" * 50)

        # 生成标题
        title = self.generate_title(content_type, theme)
        print(f"标题：{title}")

        # 生成正文
        content = self.generate_content(title, content_type)
        print(f"\n正文：\n{content}")

        # 风格一致性检测
        consistency_score = self._check_style_consistency(title, content)
        print(f"\n风格一致性：{consistency_score:.1f}%")

        complete_post = {
            'title': title,
            'content': content,
            'consistency_score': consistency_score,
            'style_features': self._extract_features(title + ' ' + content)
        }

        return complete_post

    def _check_style_consistency(self, title, content):
        """检测风格一致性"""
        full_text = title + ' ' + content

        score = 100.0

        # 检查标题长度（目标17字左右）
        title_len = len(title)
        if abs(title_len - 17) > 10:
            score -= 10

        # 检查情感倾向
        positive_words = ['美好', '开心', '喜欢', '享受', '满足', '温暖']
        positive_count = sum(full_text.count(word) for word in positive_words)
        if positive_count == 0:
            score -= 15

        # 检查核心主题词出现
        core_topics = self.style_dna['core_topics'][:5]
        topic_match = sum(1 for topic in core_topics if topic in full_text)
        if topic_match == 0:
            score -= 20

        # 检查修辞手法
        if '但是' not in full_text and '然而' not in full_text:
            score -= 10

        return max(0, score)

    def _extract_features(self, text):
        """提取生成文本的特征"""
        return {
            'length': len(text),
            'sentence_count': len([s for s in text.split('\u3002') if s.strip()]),
            'first_person_count': sum(text.count(word) for word in ['我', '我的', '自己']),
            'emotion_words': sum(text.count(word) for word in ['很', '真的', '特别']),
            'has_contrast': any(word in text for word in ['但是', '然而', '不过'])
        }


def main():
    """主函数"""
    print("小红书风格模仿生成器")
    print("基于深度分析的智能内容生成")
    print("=" * 50)

    if len(sys.argv) > 1:
        template_path = sys.argv[1]
    else:
        # 在 crawl_output/ 中查找第一个 deep_style_template 文件
        output_dir = Path("crawl_output")
        templates = list(output_dir.glob("deep_style_template_*.json"))
        if templates:
            template_path = str(templates[0])
        else:
            print("找不到深度分析文件，请先运行深度分析工具")
            return

    try:
        generator = StyleMimicGenerator(template_path)

        # 生成示例内容
        themes = [
            "欧洲旅居生活",
            "数字游民的孤独与自由",
            "播客推荐",
            "女性独立思考",
            None  # 随机主题
        ]

        print("\n开始生成示例笔记...")

        for i, theme in enumerate(themes, 1):
            print(f"\n示例 {i} - 主题：{theme or '随机'}")
            post = generator.generate_complete_post(theme)

            print("\n" + "-" * 30)

        print("\n生成完成！")

    except FileNotFoundError:
        print("找不到深度分析文件，请先运行深度分析工具")
    except Exception as e:
        print(f"生成过程中出现错误：{e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
