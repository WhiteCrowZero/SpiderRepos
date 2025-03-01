import time
import logging
from functools import wraps
from flask_cors import CORS
from urllib.parse import urlparse
from barrage_spider import Bilibili
from flask import Flask, request, jsonify
from data_cluster import load_barrage, TextPreprocessor, dynamic_clustering, convert_clusters

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*", "methods": ["GET", "POST"], "allow_headers": "*"}})

# 配置日志记录
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('API_DEBUG')


def generate_cookie_string(cookie_list):
    """
    将 Cookie 字典列表转换为浏览器可识别的 Cookie 字符串

    参数:
        cookie_list (list): Cookie字典列表，格式示例：
            [{'name': 'buvid3', 'value': '...'}, ...]

    返回:
        str: 标准Cookie字符串，格式示例：
            "buvid3=31880...; b_nut=1739698111; ..."
    """
    cookie_pairs = []
    for cookie in cookie_list:
        # 过滤无效的 Cookie 条目
        if not isinstance(cookie, dict):
            continue
        if 'name' not in cookie or 'value' not in cookie:
            continue

        # 过滤特殊参数
        name = cookie['name']
        if name == 'bmg_af_switch' or name == 'bmg_src_def_domain':
            continue

        # 处理特殊字符的编码 (如包含分号需转义)
        name = str(name).strip()
        value = str(cookie['value']).replace(';', '%3B').replace(',', '%2C')

        cookie_pairs.append(f"{name}={value}")

    return '; '.join(cookie_pairs)


def validate_request(f):
    """请求验证装饰器"""

    @wraps(f)
    def wrapper(*args, **kwargs):
        # 记录请求详情
        logger.debug(f"收到请求: {request.method} {request.url}")
        logger.debug(f"请求头: {dict(request.headers)}")
        logger.debug(f"请求体: {request.get_data(as_text=True)}")

        # 内容类型验证
        if request.method == 'POST' and not request.is_json:
            logger.warning("无效的内容类型")
            return jsonify({"code": 400, "message": "需要JSON格式请求体"}), 400

        return f(*args, **kwargs)

    return wrapper


def is_valid_url(url):
    """增强型URL验证"""
    try:
        result = urlparse(url)
        if not all([result.scheme, result.netloc]):
            return False

        # 协议白名单
        if result.scheme not in ['http', 'https']:
            return False

        # 域名黑名单（示例）
        if 'localhost' in result.netloc or '127.0.0.1' in result.netloc:
            return False

        return True
    except:
        return False


def check_data(req_data):
    # 参数校验
    if not req_data:
        raise ValueError("请求体不能为空")

    target_url = req_data.get('url')
    if not target_url:
        raise ValueError("缺少URL参数")
    if not is_valid_url(target_url):
        raise ValueError("无效的URL格式")
    if '?' in target_url:
        target_url = target_url.split('?')[0]
    print(target_url)

    cookie_data = req_data.get('cookie')
    if not cookie_data:
        raise ValueError('缺少Cookie参数')
    cookie = generate_cookie_string(cookie_data)
    print(cookie)
    return cookie, target_url


def spider_barrage(cookie, target_url):
    launcher = Bilibili(cookie=cookie, target_url=target_url)
    success = launcher.execute_scrapy()
    if success:
        print("任务已成功启动")
    else:
        print("任务启动失败，请检查日志")
        return False

    # 等待抓取数据
    time.sleep(10)

    # 取消任务
    cancel_success = launcher.execute_cancel()
    cancel_success = launcher.execute_cancel()
    if cancel_success:
        print("任务已成功取消")
        time.sleep(2)
        return True
    else:
        return False


def process_data(url):
    # 加载数据
    documents = load_barrage(url)

    # 数据预处理
    preprocessor = TextPreprocessor(stopwords_path='stopwords.txt')
    cleaned_documents = []
    for text in documents:
        processed = preprocessor.full_preprocess(text)
        if processed and len(processed) >= 5:
            cleaned_documents.append(" ".join(processed))

    # 聚类并转化数据
    final_labels, final_clusters = dynamic_clustering(cleaned_documents)
    data = convert_clusters(final_clusters)
    return data


@app.route('/api/analyze', methods=['POST'])
@validate_request
def analyze():
    try:
        req_data = request.get_json()
        logger.debug(f"请求参数: {req_data}")

        # 参数校验阶段
        try:
            cookie, target_url = check_data(req_data)
        except ValueError as e:  # 明确捕获数据校验异常
            logger.warning(f"参数校验失败: {str(e)}")
            return jsonify({
                "code": 400,
                "message": f"请求参数错误: {str(e)}"
            }), 400  # Bad Request

        # 爬虫执行阶段
        success = spider_barrage(cookie, target_url)
        if not success:
            return jsonify({
                "code": 500,
                "message": "数据抓取服务暂时不可用"
            }), 500  # Internal Server Error

        # 数据处理阶段
        try:
            processed_data = process_data(target_url)
            print(processed_data)
            if not processed_data:
                return jsonify({
                    "code": 500,
                    "message": "数据处理异常"
                }), 500  # Internal Server Error
        except Exception as e:
            logger.warning(f"数据处理异常: {str(e)}")
            return jsonify({
                "code": 500,
                "message": "数据处理异常"
            }), 500  # Internal Server Error

        # 成功响应
        return jsonify({
            "code": 200,
            "data": {
                "categories": processed_data
            },
            "message": "success"
        }), 200

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        return jsonify({
            "code": 500,
            "message": f"服务器内部错误: {str(e)}"
        }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
