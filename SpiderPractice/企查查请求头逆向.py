#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 企查查请求头逆向.py
Author      : wzw
Date Created: 2025/2/23
Description : 对请求同中的自定义请求数据进行逆向：
              1. 一个是自动生成的类似 da4728817277230574d7，
              2. 一个是HTML页面中写死的 x-pid，但随着查询关键字不同会变化，翻页没有变化
              解决思路就是第一次请求先请求正常网页，拿到 pid 后，带着 pid 去请求接口就 OK 了
              请求接口：https://www.qcc.com/api/search/searchMulti
              请求方式：POST

              目前问题：
                1. 特别容易被封号
                2. 直接请求得到的是扫码登录页面
                3. 无法得到正确的 pid（和查询关键字绑定）
"""

"""
逆向参数分析：
x-pid:
    js: e.headers["x-pid"] = window.pid
    html: <script>window.pid='597431c279c2106a6ee43867b2ac1ff8'; window.tid='3701b55c139082c1913e9df42813b2c6'</script>
#####################################################################################################################
da4728817277230574d7:
    (0,a.default)(e)),  # 经过这行，就有了这个参数，所以进到 a.default 这个函数一看便知
    -------------------------------------------------------------------------
    i.default = function(e) {
                var t = e.url.replace(e.baseURL, "")
                  , n = a.default.stringify(e.params || {});
                n && (t += (-1 === t.indexOf("?") ? "?" : a.default.options.delimiter || "&") + n),
                t = t.toLowerCase();
                # 那个加密的请求头参数的键 i 和值 u 就是通过这个生成
                var i = (0,o.default)(t, e.data)
                  , u = (0,r.default)(t, e.data, (0,s.default)());
                e.headers[i] = u
            }
            --------------------------------------------------------
            e.data: 就是请求参数
            {
                "searchKey": "小米",
                "pageIndex": 2,
                "pageSize": 20
            }
            t: 就是请求接口
            /api/search/searchmulti
            s.default():就是写死的 window.tid，HTML 写死的，3701b55c139082c1913e9df42813b2c6，随着请求参数变化并不会变化
                var _default = _exports.default = function _default() {
                    var list = ["w", "i", "n", "d", "o", "w", ".", "t", "i", "d"];
                    return eval(list.join(""))
                }
    -------------------------------------------------------------------------
    i:
        i.default = function() {
            var e = arguments.length > 1 && void 0 !== arguments[1] ? arguments[1] : {}
              , t = (arguments.length > 0 && void 0 !== arguments[0] ? arguments[0] : "/").toLowerCase()
              , n = JSON.stringify(e).toLowerCase();
            return (0, a.default)(t + n, (0, o.default)(t)).toLowerCase().substr(8, 20)
        }
    ---> 
        a.default:
            i.default = function(e, t) {
                return (0,a.default)(e, t).toString()
            }
            a.default:
                _createHmacHelper: function(t) {
                    return function(e, n) {
                        return new p.HMAC.init(t,n).finalize(e)
                    }
                }
                这里看出这就是一个 HMAC 加密算法
                这是加密后的结果：7641d5bb0607b84baa693abd36dad3e0b0e7e6cc3412a6f99d8b388f5a05bf2274a6c9ec66eb574df502ed5664f2056350c550ff129cc1caafaba2ae88319c86
                有128位长度，比较后是标准的 HMAC-SHA512
        ---------------------------------------------------------------------
        o.default:
            i.default = function() {
                for (var e = (arguments.length > 0 && void 0 !== arguments[0] ? arguments[0] : "/").toLowerCase(), t = e + e, n = "", i = 0; i < t.length; ++i) {
                    var o = t[i].charCodeAt() % a.default.n;
                    n += a.default.codes[o]
                }
                return n
            }
            --->
                e:/api/search/searchmulti
                t:/api/search/searchmulti/api/search/searchmulti
                a.default:
                {
                    "n": 20,
                    "codes": {
                        "0": "W",
                        "1": "l",
                        "2": "k",
                        "3": "B",
                        "4": "Q",
                        "5": "g",
                        "6": "f",
                        "7": "i",
                        "8": "i",
                        "9": "r",
                        "10": "v",
                        "11": "6",
                        "12": "A",
                        "13": "K",
                        "14": "N",
                        "15": "k",
                        "16": "4",
                        "17": "L",
                        "18": "1",
                        "19": "8"
                    }
                }
                
    ######################################################################################
        u:
        r.default:
            i.default = function() {
                var e = arguments.length > 1 && void 0 !== arguments[1] ? arguments[1] : {}
                  , t = arguments.length > 2 && void 0 !== arguments[2] ? arguments[2] : ""
                  , n = (arguments.length > 0 && void 0 !== arguments[0] ? arguments[0] : "/").toLowerCase()
                  , i = JSON.stringify(e).toLowerCase();
                return (0,
                a.default)(n + "pathString" + i + t, (0,
                o.default)(n))
            }
            ---------------------------------------------------------------------
            e: 请求参数
            {
                "searchKey": "小米",
                "pageIndex": 1,
                "pageSize": 20
            }
            t:网页的tid，固定值，为 '3701b55c139082c1913e9df42813b2c6'
            n:请求网址 /api/search/searchmulti
            ---------------------------------------------------------------------
            a.default:
                i.default = function(e, t) {
                    return (0,a.default)(e, t).toString()
                }
                --->
                    _createHmacHelper: function(t) {
                    return function(e, n) {
                        return new p.HMAC.init(t,n).finalize(e)
                    }
                    还是标准的 HMAC-SHA512加密
            ---------------------------------------------------------------------
            o.default:
                和前面一样
"""

import re
import time
import execjs
import requests
from urllib.parse import quote
from fake_useragent import UserAgent


class QCCSpider:
    def __init__(self, cookie):
        self.cookie = cookie
        self.base_headers = {
            "user-agent": UserAgent().random,
            "cookie": self.cookie
        }
        self.js_context = self._load_js_context()

    def _load_js_context(self):
        """加载JS加密环境"""
        with open('企查查逆向.js', 'r', encoding='utf-8') as f:
            js_code = f.read()
        return execjs.compile(js_code)

    def _generate_headers(self, pid):
        """生成请求头"""
        return {
            "content-type": "application/json",
            "user-agent": UserAgent().random,
            "x-pid": pid,
            "x-requested-with": "XMLHttpRequest",
            "cookie": self.cookie
        }

    # def get_pid(self, search_key):
    #     """获取PID参数"""
    #     if len(search_key) < 2:
    #         raise ValueError("查询字符最少需要两个字符")
    #
    #     # 使用quote进行URL编码
    #     # encoded_key = quote(search_key, safe='')
    #
    #     url = f"https://www.qcc.com/web/search?key={search_key}"
    #     print(url)
    #
    #     response = requests.get(url, headers=self.base_headers)
    #     if match := re.search(r"<script>window.pid=(.*?);", response.text, re.S):
    #         print(match.group(1).strip("'"))
    #         return match.group(1).strip("'")
    #     return None

    def get_encrypted_params(self, endpoint, data):
        """调用JS加密生成请求参数"""
        encrypted = self.js_context.call(
            'get_headers_params',
            endpoint,
            data
        )
        return {
            "headers": {encrypted['key']: encrypted['value']},
            "data": encrypted['data']
        }

    def fetch_data(self, search_key, page, page_size=20):
        """执行数据查询"""
        # pid = self.get_pid(search_key)
        pid = '5c94d897dfb33d8e8d3134fe5cc47e53'
        if not pid:
            return None

        endpoint = "/api/search/searchMulti"
        request_data = {
            "searchKey": search_key,
            "pageIndex": page,
            "pageSize": page_size
        }

        # 生成加密参数
        encrypted = self.get_encrypted_params(endpoint, request_data)

        # 构造完整请求头
        headers = self._generate_headers(pid)
        headers.update(encrypted["headers"])

        # 发送请求
        response = requests.post(
            url="https://www.qcc.com/api/search/searchMulti",
            headers=headers,
            data=encrypted["data"]  # 这是请求负载，不是请求载荷，要使用data，而不是json
        )
        return response.json()

    def paginate(self, search_key, max_pages, interval=5):
        """分页查询"""
        for page in range(1, max_pages + 1):
            yield self.fetch_data(search_key, page)
            time.sleep(interval)


if __name__ == '__main__':
    # 配置参数
    # COOKIE = 'qcc_did=894...（完整cookie）'
    COOKIE = ''
    spider = QCCSpider(cookie=COOKIE)

    # 执行查询
    for result in spider.paginate("小米", 1):
        print(result)
