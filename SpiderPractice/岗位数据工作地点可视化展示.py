#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 岗位数据工作地点可视化展示.py
Author      : wzw
Date Created: 2025/1/21
Description : 对爬取到的岗位数据进行可视化展示
            包括：
                1. 岗位地区分布状况
                2. 岗位类型数量
                3. 技能需求分布情况
                4. （热力图）关联分析，技能与岗位频次
            目前问题：
                1. 岗位地区分布状况，数据处理有问题，两个数据库数据一起展示时数量会被覆盖
"""

import os
import re
import time
import json
import pymysql
import webbrowser
import pandas as pd
import plotly.express as px
from pymongo import MongoClient
from collections import defaultdict
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut


class JaabzDataVisualization:
    def __init__(self):
        # MySQL 数据库连接配置
        self.conn = pymysql.connect(host='localhost', user='root', password='123456', db='spider_test')
        self.cursor = self.conn.cursor()

        # MongoDB 连接配置
        self.mongo_conn = MongoClient('mongodb://localhost:27017/')
        self.mongodb = self.mongo_conn['spider_test']
        self.mongo_collection = self.mongodb['microsoft_job']

        # 地理数据配置
        self.geolocator = Nominatim(user_agent="geoapi", timeout=10)
        self.cached_locations = defaultdict(lambda: ('', None, None))
        self.load_cache()

    # 加入缓存机制，结束时保存获取到的坐标数据
    def save_cache(self, filename="temp/location_cache.json"):
        if not os.path.exists(filename):
            dir = os.path.dirname(filename)
            os.makedirs(dir, exist_ok=True)
        with open(filename, "w", encoding='utf-8') as f:
            json.dump(self.cached_locations, f, indent=4, ensure_ascii=False)

    # 加入缓存机制，开始时加载保存的坐标数据
    def load_cache(self, filename="temp/location_cache.json"):
        if not os.path.exists(filename):
            dir = os.path.dirname(filename)
            os.makedirs(dir, exist_ok=True)
        try:
            with open(filename, "r", encoding='utf-8') as f:
                self.cached_locations.update(json.load(f))
        except FileNotFoundError:
            pass

    @staticmethod
    def clean_area(area_str):
        if not area_str:
            return None

        # 清洗地区数据，去除无关字符
        pattern = r'in\s+(\w+)(?:\s+AREA)?'
        match = re.search(pattern, area_str.strip(), re.IGNORECASE)
        if match:
            return match.group(1)
        else:
            return area_str

    # 获取地区经纬度（地理编码）
    # 加入对象池机制，防止同一地理位置重复获取
    def parse_lat_lon(self, area):
        if area in self.cached_locations:
            return self.cached_locations[area]

        # 加入重试机制，应对暂时网络错误
        retries = 3  # 重试次数
        for attempt in range(retries):
            try:
                location = self.geolocator.geocode(area)
                if location:
                    lat_lon = (area, location.latitude, location.longitude)
                else:
                    lat_lon = (area, None, None)
                self.cached_locations[area] = lat_lon
                return lat_lon
            except GeocoderTimedOut:
                print(f"Timeout for {area}, retrying... ({attempt + 1}/{retries})")
                time.sleep(2)  # 等待 2 秒后重试

    def load_data_from_mysql(self):
        # 从 MySQL 加载数据
        query = "SELECT area FROM jaabz"
        self.cursor.execute(query)
        area_data = self.cursor.fetchall()
        return area_data

    def load_data_from_mongo(self):
        # 从 MongoDB 加载数据
        area_data = self.mongo_collection.find({}, {"country": 1, "_id": 0})  # 查询 MongoDB 集合中的 'country' 字段
        result = [entry['country'].upper() for entry in area_data]  # 提取 'country' 字段并返回
        return result

    def load_data(self, source='mysql'):
        """
        从指定的数据源（MySQL 或 MongoDB）加载数据
        :param source: 'mysql' 或 'mongodb'
        :return: 数据列表
        """
        if source == 'mysql':
            area_data = self.load_data_from_mysql()
            # 清洗地区数据
            result = [self.clean_area(area[0]) for area in area_data if area]
            return result
        elif source == 'mongo':
            result = self.load_data_from_mongo()
            return result
        elif source == 'all':
            # 从 MySQL 和 MongoDB 加载数据
            mysql_data = self.load_data_from_mysql()
            mongo_data = self.load_data_from_mongo()
            # 清洗地区数据
            result = mongo_data + [self.clean_area(area[0]).upper() for area in mysql_data if area]
            return result
        else:
            raise ValueError("Invalid source. Use 'mysql' or 'mongodb' or 'all'.")

    @staticmethod
    def generate_scatter(data, output_file="result/A_global_job_scatter.html"):
        """
        绘制全球岗位分布的散点热力图
        :param data: 包含 area, latitude, longitude, count 的 DataFrame
        :param output_file: 输出的 HTML 文件路径
        """
        # 确保 data 不为空
        if data is None or data.empty:
            print("No data available for scatter plot.")
            return

        # 绘制散点热力图
        fig = px.density_mapbox(
            data.iloc[1:],  # 排除第一行或调整数据范围
            lat='latitude',  # 纬度列
            lon='longitude',  # 经度列
            z='count',  # 热力值
            radius=15,  # 调整热力点半径大小
            center={"lat": 30, "lon": 0},  # 地图中心（根据实际需求调整中心坐标）
            zoom=1.5,  # 缩放级别
            mapbox_style="open-street-map",  # 地图样式，可以改为 "stamen-terrain" 或 "carto-darkmatter"
            title="全球岗位分布热力图",
            hover_data={'area': True, 'count': True}  # 悬浮显示地区名和岗位统计数量
        )

        # 调整颜色条的样式
        fig.update_coloraxes(
            colorscale="Viridis",  # 使用更鲜明的颜色方案，例如 "Viridis", "Plasma", 或 "Cividis"
            colorbar_title="岗位数量",  # 颜色条标题
            colorbar_ticks="outside",  # 颜色条刻度位置
            colorbar_tickvals=[data['count'].min(), data['count'].mean(), data['count'].max()],  # 自定义刻度
            colorbar_ticktext=["最少", "平均", "最多"]  # 自定义刻度文本
        )

        # 设置地图的地理样式
        fig.update_geos(
            showcoastlines=True,  # 显示海岸线
            coastlinecolor="Black",  # 海岸线颜色
            showland=True,  # 显示陆地
            landcolor="lightgray",  # 陆地颜色
            showocean=True,  # 显示海洋
            oceancolor="aliceblue",  # 海洋颜色
            showlakes=True,  # 显示湖泊
            lakecolor="lightblue"  # 湖泊颜色
        )

        # 调整布局和标题样式
        fig.update_layout(
            margin={"r": 10, "t": 50, "l": 10, "b": 10},  # 调整边距
            title_font=dict(size=24, color="black", family="Arial"),  # 标题样式
            hoverlabel=dict(bgcolor="white", font_size=12, font_family="Arial"),  # 悬浮提示框样式
            mapbox=dict(
                bearing=0,  # 地图旋转角度
                pitch=30  # 调整地图倾斜度，为地图增加3D效果
            )
        )

        # 保存为 HTML 文件并打开
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        fig.write_html(output_file)
        webbrowser.open(output_file)

    @staticmethod
    def generate_heatmap(data, output_file):
        """
        使用 Plotly 绘制热力图
        :param data: 包含 latitude, longitude, count 的 DataFrame
        :param output_file: 输出的 HTML 文件名
        """
        # 确保 data 不为空
        if data is None or data.empty:
            print("No data available for heatmap.")
            return

        # 绘制热力图
        fig = px.choropleth(
            data,
            locations="area",  # 区域列
            locationmode="country names",  # 区域名称模式（支持国家/地区名称）
            color="count",  # 根据岗位数量进行着色
            color_continuous_scale="Viridis",  # 颜色方案（可以替换为其他配色方案，如 'Cividis', 'Plasma' 等）
            title="全球岗位分布统计地图",  # 标题
            labels={'count': '岗位数量'}  # 图例标签
        )

        # 设置布局和样式
        fig.update_layout(
            margin={"r": 0, "t": 50, "l": 0, "b": 0},  # 调整边距
            coloraxis_colorbar=dict(
                title="岗位数量",  # 颜色条标题
                tickvals=[data['count'].min(), data['count'].mean(), data['count'].max()],  # 自定义刻度值
                ticktext=["最少", "平均", "最多"]  # 自定义刻度标签
            ),
            title_font=dict(size=24, color="black"),  # 标题样式
            geo=dict(bgcolor="white")  # 地图背景颜色
        )

        # 保存并打开 HTML 文件
        if not os.path.exists(output_file):
            dir = os.path.dirname(output_file)
            os.makedirs(dir, exist_ok=True)
        fig.write_html(output_file)
        webbrowser.open(output_file)

    def job_area_distribution(self):
        # 数据处理
        area_data = self.load_data(source='all')
        print("地区数据加载完成...")

        # 获取经纬度
        lat_lon_data = self.get_lat_lon(area_data)
        print("经纬度获取完成...")

        # 数据统计
        df_counts = self.analyze_data(lat_lon_data)
        print("数据统计完成...")

        # 可视化
        print("开始绘制可视化图表...")
        output_file = 'result/A_global_job_heatmap.html'
        self.generate_scatter(df_counts)
        self.generate_heatmap(df_counts, output_file)

    def get_lat_lon(self, area_data):
        lat_lon_data = []
        for area in area_data:
            area, latitude, longitude = self.parse_lat_lon(area)
            if latitude and longitude:
                lat_lon_data.append({'area': area, 'latitude': latitude, 'longitude': longitude})
                # 保存缓存数据
                self.save_cache()
        return lat_lon_data

    def analyze_data(self, lat_lon_data):
        df = pd.DataFrame(lat_lon_data)
        if df.empty:
            print("No valid geolocation data available.")
            return
        df_counts = df.groupby(['area', 'latitude', 'longitude'], as_index=False).size()
        df_counts.columns = ['area', 'latitude', 'longitude', 'count']
        return df_counts

    def main(self):
        # 执行所有可视化分析
        self.job_area_distribution()


if __name__ == "__main__":
    vis = JaabzDataVisualization()
    vis.main()
