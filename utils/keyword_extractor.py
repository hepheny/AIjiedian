"""
关键词提取工具
用于中文关键词提取和相似度计算
"""

import jieba
import jieba.analyse
import re
from typing import List, Set

class KeywordExtractor:
    """中文关键词提取和匹配工具"""
    
    def __init__(self, stopwords_file=None, max_keywords=5):
        """
        初始化关键词提取器
        
        参数:
            stopwords_file: 停用词文件路径
            max_keywords: 最大提取关键词数量
        """
        self.max_keywords = max_keywords
        self.stopwords = self.load_stopwords(stopwords_file)
        
        # 配置jieba
        jieba.initialize()
        
        # 添加自定义词典（可根据需要扩展）
        self.custom_dict = {
            "需求单", "配置时间", "研发", "测试", "上线", "版本", "功能",
            "模块", "接口", "数据库", "前端", "后端", "移动端", "网页端"
        }
        for word in self.custom_dict:
            jieba.add_word(word)
    
    def load_stopwords(self, stopwords_file):
        """加载停用词"""
        stopwords = set()
        if stopwords_file:
            try:
                with open(stopwords_file, 'r', encoding='utf-8') as f:
                    for line in f:
                        word = line.strip()
                        if word:
                            stopwords.add(word)
            except FileNotFoundError:
                pass
        
        # 添加默认停用词
        default_stopwords = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都',
            '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会',
            '着', '没有', '看', '好', '自己', '这', '中', '为', '和', '与',
            '对', '或', '等', '以及', '或者', '但是', '因为', '所以', '如果',
            '那么', '然后', '而且', '但是', '不过', '因此', '于是'
        }
        stopwords.update(default_stopwords)
        return stopwords
    
    def clean_text(self, text):
        """清理文本，去除特殊字符和空格"""
        if not isinstance(text, str):
            text = str(text)
        
        # 去除HTML标签
        text = re.sub(r'<[^>]+>', '', text)
        # 去除特殊字符，保留中文、英文、数字
        text = re.sub(r'[^\w\u4e00-\u9fff\s\-\.]', ' ', text)
        # 去除多余空格
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def extract_keywords(self, text):
        """
        提取文本的关键词
        
        参数:
            text: 输入文本
            
        返回:
            List[str]: 关键词列表
        """
        if not text:
            return []
        
        # 清理文本
        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return []
        
        try:
            # 使用TF-IDF提取关键词
            keywords = jieba.analyse.extract_tags(
                cleaned_text,
                topK=self.max_keywords,
                withWeight=False,
                allowPOS=('n', 'vn', 'v', 'nr', 'ns', 'nt', 'nz')
            )
            
            # 过滤停用词
            filtered_keywords = []
            for word in keywords:
                if word not in self.stopwords and len(word) > 1:
                    filtered_keywords.append(word)
            
            return filtered_keywords
            
        except Exception as e:
            print(f"关键词提取错误: {e}")
            # 如果提取失败，使用简单的分词
            words = jieba.lcut(cleaned_text)
            return [word for word in words if len(word) > 1 and word not in self.stopwords]
    
    def calculate_similarity(self, keywords1, keywords2):
        """
        计算两组关键词的Jaccard相似度
        
        参数:
            keywords1: 第一组关键词
            keywords2: 第二组关键词
            
        返回:
            float: 相似度分数 (0-1)
        """
        if not keywords1 or not keywords2:
            return 0.0
        
        set1 = set(keywords1)
        set2 = set(keywords2)
        
        # 计算交集和并集
        intersection = set1.intersection(set2)
        union = set1.union(set2)
        
        if not union:
            return 0.0
        
        return len(intersection) / len(union)
    
    def find_best_match(self, query_keywords, candidates, threshold=0.3):
        """
        在候选列表中查找最佳匹配
        
        参数:
            query_keywords: 查询关键词列表
            candidates: 候选文本列表
            threshold: 匹配阈值
            
        返回:
            tuple: (最佳匹配索引, 相似度分数, 匹配的关键词)
        """
        best_index = -1
        best_score = 0
        best_match_keywords = []
        
        for i, candidate in enumerate(candidates):
            if not candidate:
                continue
            
            candidate_keywords = self.extract_keywords(candidate)
            similarity = self.calculate_similarity(query_keywords, candidate_keywords)
            
            if similarity > best_score and similarity >= threshold:
                best_score = similarity
                best_index = i
                best_match_keywords = candidate_keywords
        
        return best_index, best_score, best_match_keywords