#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : data_cluster.py
Author      : wzw
Date Created: 2025/3/1
Description : Add your script's purpose here.
"""
import re
import jieba
import pymysql
import numpy as np
from collections import defaultdict
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer

import os

os.environ["LOKY_MAX_CPU_COUNT"] = "8"


def load_barrage(video_url):
    """根据视频URL查询弹幕内容列表"""
    # 数据库配置（需根据实际情况修改）
    db_config = {
        'host': '192.168.136.131',
        'port': 3306,
        'user': 'root',
        'password': '123456',
        'database': 'bilibili',
        'charset': 'utf8mb4'
    }
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()
    sql = """
        SELECT
          content
        FROM
          barrage
        WHERE
          video_id = (SELECT video_id FROM video_info WHERE video_url = % s LIMIT 1);
    """

    try:
        cursor.execute(sql, (video_url,))
        contents = [row[0] for row in cursor.fetchall()]
        cursor.close()
        conn.close()
        return contents
    except Exception as e:
        print(f"加载数据错误: {str(e)}")
        cursor.close()
        conn.close()
        return []


class TextPreprocessor:
    def __init__(self, stopwords_path=None):
        # 配置需要保留的基础标点（可根据需求调整）
        self.keep_punctuation = {'，', '。', '！', '？', '；', '：', '、'}
        # 加载停用词表
        self.stopwords = self.load_stopwords(stopwords_path) if stopwords_path else set()

    def load_stopwords(self, path):
        with open(path, 'r', encoding='utf-8') as f:
            return set(line.strip() for line in f)

    def clean_punctuation(self, text):
        """处理特殊标点符号"""
        # 移除《》、()等特殊符号（保留内容）
        text = re.sub(r'[《》()（）【】“”‘’<>＜＞]', '', text)
        # 处理重复标点（保留最后一个）
        text = re.sub(r'([!?,.;:])\1+', r'\1', text)
        return text

    def reduce_repetition(self, text, max_repeat=2):
        """处理重复字符（支持中英文）"""
        # 匹配连续重复的字符（至少重复max_repeat+1次）
        pattern = r'([\u4e00-\u9fa5a-zA-Z])\1{%d,}' % max_repeat
        return re.sub(pattern, lambda m: m.group(1) * max_repeat, text)

    def full_preprocess(self, text):
        """完整预处理流程"""
        # 标点清理
        text = self.clean_punctuation(text)
        # 处理重复词
        text = self.reduce_repetition(text)
        # 分词处理
        words = jieba.lcut(text)
        # 停用词过滤
        return [word for word in words if word not in self.stopwords and word.strip()]


def dynamic_clustering(texts, max_clusters=5, min_samples_ratio=0.05):
    """
    改进版动态文本聚类算法（支持中英文）

    :param texts: 输入文本列表 ["文本1", "文本2", ...]
    :param max_clusters: 最大允许分类数（默认5）
    :param min_samples_ratio: 最小簇样本比例（默认5%）
    :return: (分类标签列表, 类别说明字典)
            标签示例：[0, 1, -1, ...]（-1表示其他类）
            类别说明示例：{
                0: {'samples':5, 'representative':"代表性文本"},
                1: {'samples':3, 'representative':"典型文本"},
                -1: {'samples':2, 'representative':"其他文本"}
            }
    """
    # 1. 文本向量化（增加中文支持）
    vectorizer = TfidfVectorizer(max_features=5000,
                                 stop_words='english',  # 英文停用词
                                 token_pattern=r'(?u)\b\w\w+\b')  # 中文兼容
    X = vectorizer.fit_transform(texts)

    # 2. 动态聚类
    kmeans = KMeans(n_clusters=min(max_clusters, len(texts)), random_state=42)
    labels = kmeans.fit_predict(X)

    # 3. 计算聚类特征
    cluster_info = defaultdict(list)
    for idx, (text, label) in enumerate(zip(texts, labels)):
        cluster_info[label].append({
            'index': idx,
            'text': text,
            'distance': np.linalg.norm(X[idx].toarray() - kmeans.cluster_centers_[label])
        })

    # 4. 筛选有效类别（基于样本数量和中心距离）
    valid_clusters = []
    for label, items in cluster_info.items():
        avg_distance = np.mean([item['distance'] for item in items])
        valid_clusters.append({
            'label': label,
            'count': len(items),
            'avg_distance': avg_distance,
            'items': sorted(items, key=lambda x: x['distance'])
        })

    # 按样本数量和质量排序，取前四个
    valid_clusters.sort(key=lambda x: (-x['count'], x['avg_distance']))

    # 5. 动态合并策略
    final_clusters = {}
    other_cluster = []
    min_samples = max(1, int(len(texts) * min_samples_ratio))

    for cluster in valid_clusters[:max_clusters - 1]:  # 保留前N-1个有效类
        if cluster['count'] >= min_samples:
            final_clusters[cluster['label']] = {
                'samples': cluster['count'],
                'representative': cluster['items'][0]['text'],  # 取距离最近的样本
                'whole': [cluster['items'][1]['text'], cluster['items'][2]['text']] if len(cluster['items']) >= 3 else [
                    cluster['items'][1]['text']] if len(cluster['items']) >= 2 else []  # 所有数据前2条
            }
        else:
            other_cluster.extend(cluster['items'])

    # 处理剩余类别
    if valid_clusters[max_clusters - 1:]:
        other_cluster.extend([item for cluster in valid_clusters[max_clusters - 1:]
                              for item in cluster['items']])

    # 创建其他类别
    if other_cluster:
        final_clusters[-1] = {
            'samples': len(other_cluster),
            'representative': min(other_cluster, key=lambda x: x['distance'])['text']
        }

    # 6. 生成最终标签映射
    label_mapping = {}
    for new_label, data in enumerate(final_clusters.items()):
        if data[0] != -1:
            label_mapping[data[0]] = new_label

    final_labels = []
    for label in labels:
        final_labels.append(label_mapping.get(label, -1))

    return final_labels, final_clusters


def convert_clusters(input_clusters):
    # 计算总样本数（排除-1类）
    total = sum(v['samples'] for k, v in input_clusters.items() if k != -1)

    # 处理正常聚类
    main_clusters = []
    for idx, (label, cluster) in enumerate(
            sorted([(k, v) for k, v in input_clusters.items() if k != -1],
                   key=lambda x: x[0])
    ):
        main_clusters.append({
            "name": f"观点{idx + 1}",
            "ratio": round(cluster['samples'] / total, 2),
            "opinions": cluster['whole'],
            "summary": cluster['representative'].replace(' ', '')  # 去除分词空格
        })

    # 处理异常聚类
    other_cluster = {
        "name": "其他观点",
        "ratio": round(input_clusters.get(-1, {}).get('samples', 0) / total, 2),
        "opinions": input_clusters.get(-1, {}).get('whole', []),
        "summary": input_clusters.get(-1, {}).get('representative', '').replace(' ', '')
    }

    return main_clusters + [other_cluster]


if __name__ == '__main__':
    # 加载数据
    target_url = 'https://www.bilibili.com/video/BV1iY4y1L74b/'
    documents = load_barrage(target_url)
    print('原数据长度：', len(documents))

    # 数据预处理
    preprocessor = TextPreprocessor(stopwords_path='stopwords.txt')
    cleaned_documents = []
    for text in documents:
        processed = preprocessor.full_preprocess(text)
        if processed and len(processed) >= 5:
            cleaned_documents.append(" ".join(processed))
    print('预处理后数据长度：', len(cleaned_documents))

    # 聚类
    final_labels, final_clusters = dynamic_clustering(cleaned_documents)
    print("聚类结果标签:", final_labels)
    print("聚类结果文本:", final_clusters)

    # 处理结果
    cluster = convert_clusters(final_clusters)
    print("转化后结果:", cluster)
