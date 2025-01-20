# SpiderPractice

日常的爬虫代码小练习

---

## 作者信息

**作者**：WhiteCrowZero

**邮箱**：zeroxyzwzw@gmail.com

**GitHub**：[WhiteCrowZero](!https://github.com/WhiteCrowZero)

**项目地址**：[SpiderPractice](!https://github.com/WhiteCrowZero/SpiderPractice)

---

## 时间线

- **2025/1/21**
    - 待定

- **2025/1/20**
    - **新增**：`微软招聘数据基于Redis存入MongoDB.py`
        - **描述**：抓取微软招聘官网数据，先转成`md5`格式存入 Redis 中，基于此去重后再存入 MongoDB 中
        - **目的**：练习使用`Redis`和`MongoDB`，并尝试使用`pymongo`库、`redis`库
    - **修改**：`统计py代码数量.py`_（现更名为`python_code_counter.py`）_ 支持命令行参数控制
        - **描述**：更名为`python_code_counter.py`，通过命令行指定路径、排除文件列表和输出结果文件
        - **目的**：让程序运行更方便、更专业

- **2025/1/19**
    - **新增**：`BOSS直聘_查询部分.py`
        - **描述**：使用 Selenium 模拟在 BOSS直聘查询指定岗位
        - **主要问题**：
            1. 查询结果页面，如何获取到所有岗位的信息，并保存到文件中
            2. 使用selenium极易被反爬，如何应对反爬的验证码
            3. 查询访问链接时出现极大的问题，不知道为什么，链接在几秒之间不断转换，之后才变成正常的链接

- **2025/1/18**
    - **新增**：`Tencent招聘数据抓取.py`
        - **描述**：抓取腾讯招聘官网数据 (`https://careers.tencent.com/search.html`)
        - **目的**：练习数据库`MySQL`的连接与操作，以及`pymysql`库的使用
    - **新增**：`ali_recruitment_scraper.py`
        - **描述**：爬取阿里相关招聘信息 (`https://talent.taotian.com/off-campus/position-list?lang=zh`)
        - **目的**：练习数据库`MySQL`的连接与操作，以及`pymysql`库的使用

- **2025/1/17**
    - **新增**：`Jaabz招聘网站数据入库.py`
        - **描述**：改进原本爬虫代码，并加入存入数据库功能
        - **目的**：练习数据库`MySQL`的连接与操作，以及`pymysql`库的使用
    - **新增**：`B站爬虫.py`
        - **描述**：模仿 ACG 助手，逐步实现字幕、弹幕、视频抓取等功能，完成对 B 站的全面分析抓取（目前实现了字幕和视频、音频的抓取）
        - **主要问题**：
            1. cookie动态化
            2. 合并视频和音频成为完整的音视频
            3. 评论获取
            4. 高码率视频下载
            5. 目前获取到的视频和音频是分开的，如何合并到一起

- **2025/1/16**
    - **新增**：`统计py代码数量.py`
        - **描述**：统计指定文件或文件夹下所有 `.py` 文件的代码行数，并分类统计（注释、代码、空行）

- **2025/1/15**
    - **新增**：`静态网页案例_豆瓣电影.py`
        - **描述**：以豆瓣电影 TOP250 为例，使用`Xpath`提取网页数据
        - **目的**：练习静态网站数据 `Xpath` 提取和 `requests` 库的基本使用
