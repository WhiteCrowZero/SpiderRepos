from urllib.parse import urlparse
from flask import Flask, request, jsonify
from flask_cors import CORS
import time
import logging
from functools import wraps

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*", "methods": ["GET", "POST"], "allow_headers": "*"}})

# 配置日志记录
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger('API_DEBUG')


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


@app.route('/api/analyze', methods=['POST'])
@validate_request
def analyze():
    try:
        req_data = request.get_json()
        logger.debug(f"请求参数: {req_data}")

        # 参数校验
        if not req_data:
            raise ValueError("请求体不能为空")

        target_url = req_data.get('url')
        if not target_url:
            raise ValueError("缺少URL参数")

        if not is_valid_url(target_url):
            raise ValueError("无效的URL格式")

        # 模拟处理延迟（测试超时用）
        time.sleep(1)  # 可调整此值测试不同延迟场景

        # 返回模拟数据
        return construct_response()

    except Exception as e:
        logger.error(f"处理失败: {str(e)}", exc_info=True)
        return jsonify({
            "code": 500,
            "message": f"服务器内部错误: {str(e)}"
        }), 500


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


def construct_response():
    """构造标准响应结构"""
    sample_data = {
        "categories": [
            {
                "name": "技术观点",
                "ratio": 0.35,
                "opinions": ["AI将改变开发模式", "低代码平台兴起"],
                "summary": "技术领域呈现智能化发展趋势"
            },
            {
                "name": "产品设计",
                "ratio": 0.28,
                "opinions": ["用户体验优先", "无障碍设计受重视"],
                "summary": "产品设计趋向人性化创新"
            },
            {
                "name": "商业模式",
                "ratio": 0.22,
                "opinions": ["订阅制成为主流", "生态化运营策略"],
                "summary": "商业创新聚焦可持续性"
            },
            {
                "name": "行业趋势",
                "ratio": 0.15,
                "opinions": ["元宇宙技术演进", "Web3.0应用探索"],
                "summary": "新兴技术推动产业变革"
            }
        ]
    }
    time.sleep(5)
    return jsonify({
        "code": 200,
        "message": "success",
        "data": {
            "categories": sample_data["categories"]
        }
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
