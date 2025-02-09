#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 七麦analysis参数逆向.py
Author      : wzw
Date Created: 2025/2/8
Description : 对七麦网站的接口进行参数逆行
                网站：https://www.qimai.cn/rank/offline
                接口：https://api.qimai.cn/rank/offline?analysis=ew8nHiYrSQ14WAcUKyVwQSgMMhw1PTNBfHMEHSx9f1QqMykBNS50BXoZKRt3XDcMBQ9FRDoWHkUCCgoWWQMACwEWHDoWBgBbVFUJB1FWUV84Wkk%3D&status=3&date=2025-02-08&sdate=2025-02-08&edate=2025-02-08&country=cn&genre=36&option=4&page=3
                加密参数：analysis
                问题：
                    1. 参数 s 与 cookie 相关，暂时无法破解
"""
from sympy.core.random import random

"""
# 分析

--------------------------------------------------------------------------------------
function o(n) {
    t = N,
    [c2, f2, s2, d2, m2, l2, p2, f2, m2, s2, v2, h2][M](function(n) {
        t += R[y2](g2 + n)
    });
    var t, e = t;
    return R[w2][e](n)
}
---》
function o(n) {
    var t, e = 'fromCharCode';      # 前面的所有操作都是在生成这个字符串
    # String.fromCharCode() 静态方法返回由指定的 UTF-16 码元序列创建的字符串。
    return window['String']['fromCharCode'](n)
}
--------------------------------------------------------------------------------------
# i[Qt] 
function h(n, t) {
    t = t || u();                # t 为真，t 就是 t，这一行可以直接删除
    for (var e = (n = n[$5](N))[z], r = t[z], a = q5, i = H; i < e; i++)
        n[i] = o(n[i][a](H) ^ t[(i + 10) % r][a](H));
    return n[I5](N)
}
---》
# 参数 n 就是 a，参数 t 就是 d
function h(n, t) {
    # String 的 charCodeAt() 方法返回一个整数，表示给定索引处的 UTF-16 码元，其值介于 0 和 65535 之间。
    for (var e = n.length, r = t.length, a = 'charCodeAt', i = 0; i < e; i++)       # 这就是循环对 n 中的每个字符进行处理
        n[i] = o(n[i]['charCodeAt'](0) ^ t[(i + 10) % r]['charCodeAt'](0));     # 现在还要解决 o 方法
    return n['join']('')
}

---------------------------------------------------------------------------------------------

# i[Jt] 方法
function p(t) {
    t = R[V5](t)[T](/%([0-9A-F]{2})/g, function(n, t) {
        return o(Y5 + t)        # 没有被调用，也可以删去
    });
    try {
        return R[Q5](t)         # 只调用这部分，下面异常处理可删掉
    } catch (n) {
        return R[W5][K5](t)[U5](Z5)
    }
}
-----》》》》》
function p(t) {
    # t 就是 a 拼接的字符串（其他参数拼在一起的）
    # encodeURIComponent() 函数通过将特定字符的每个实例替换成代表字符的 UTF-8 编码的一个、两个、三个或四个转义序列来编码 URI（只有由两个“代理”字符组成的字符会被编码为四个转义序列）。
    
    t = window['encodeURIComponent'](t)['replace'](/%([0-9A-F]{2})/g, function(n, t) { 
        return o('0x' + t)
    });
    
    # Window 接口的 btoa() 方法可以将一个二进制字符串（例如，将字符串中的每一个字节都视为一个二进制数据字节）编码为 Base64 编码的 ASCII 字符串。
    return window['btoa'](t)
}
-----》》》》

function p(t) {
    return window['btoa'](t)
}

--------------------------------------------------------------------------------------

# 再分析 d 
d = (0,i[zt])(Bt, B)        # d 是在最开始初始化的一个参数
--> d = 'xyz517cda96efgh'

--------------------------------------------------------------------------------------||||||||||||||||||||||||||||||||||
# i[Zt] 方法

function s(n) {
    var n = new window[M5](T5 + n + P5);
    return (n = R[I][C5][A5](n)) ? R[y2](n[2]) : $
}
---->
function s(n) {
    # n = 'syncd'，下面是对 n 的一个拼接
    var n = new R[M5]('(^| )' + n + '=([^;]*)(;|$)');
    # unescape() 函数计算一个新的字符串，将其中的十六进制转义序列替换为它们所代表的字符。转义序列可能是由 escape() 等函数引入的。
    return (n = window['document']['cookie']['match'](n)) ? window['unescape'](n[2]) : $
}
总结：返回数据与 cookie 有关，只要网页不刷新，会话不变，这个数据可以暂时写死，每次新的请求，新的cookie要更换

--------------------------------------------------------------------------------------
# 处理 s
s = c[x][k][Rt] = -(0,i[Zt])(l) || +new R[K] - r2 * n);     # n 始终是 undefined
---> s = c[x][k][Rt] = -(0,i[Zt])(l)        # 解决 -(0,i[Zt])(l) 即可，即 -i[Zt](l)

--------------------------------------------------------------------------------------

r = +new R[K] - (s || H) - 1661224081041,   # 这就是 r 的生成方式
--》r = +new window[Date] - (s || 0) - 1661224081041,        # 现在多了个加密参数 s ，还要解决 s

--------------------------------------------------------------------------------------

a = [];         # 初始化一个空列表

a[b](t[Ot][n])      # 把其余的参数 push 到 a 列表中
--》 a['push'](Object['params'])

a = a[jt]()[I5](N)      # 把这个列表拼接成字符串
--> a = a['sort']()['join']('')

a = (0,i[Jt])(a)    # 对 a 调用一次 i[Jt] 方法

a = (a += p + t[qt][T](t[Tt], N)) + (p + r) + (p + 3),      # 把 a 字符串和其他字符串进行拼接
--》 a = (a += '@#' + '/rank/offline') + ('@#' + r) + ('@#' + 3)
目前 r 不知道，多了一个新的加密参数，我们再解决 r

--------------------------------------------------------------------------------------------

# 核心代码
e = (0,i[Jt])((0,i[Qt])(a, d))
e 就是 analysis， 现在要获取的就是 i[Jt] 和 i[Qt] 这两个方法，以及 a 和 d 两个加密参数，我们继续往上找，先找 a

"""

import re
import time
import json
import requests
import execjs
from fake_useragent import UserAgent
from datetime import datetime, timedelta


class Qimai:
    # 准备请求所需信息
    headers = {
        "Cookie": "qm_check=A1sdRUIQChtxen8pI0dAOTQ+GRdzfX0QZlkBAwgGUC03HBd1QlhAXFEGFUdASAFKBQcCAQAABBFFIg4aHRoOBnMDARlGR2dQOVdICAolAGgCHBl0B3xUV05KVFsZXVJRWxsKFghJVktYVElWBRVP; PHPSESSID=6l76tkc8997pj0rajliam6ua8s; USERINFO=7%2FfkBBXuwYBzGafViEk9fVqMHHzQ8y8lSsteL3dLczRx5h36V11%2BhKux4zg%2BJWGPDNpC1pXaYAJjPHFygB5EF75fQ0LYZ29EMXNmo%2F6fQgHu4Evy3G39GOduazJYEUH3VgcBTAcxQ9xzSEHD4%2FNOhwylGZOSMNR1; aso_ucenter=383fk4hAia%2FIrm79QFCO3ycCozFiaZyynTFbGkSy6rADH1ApZ7L2DtaoO3xNF%2F9TjOs; AUTHKEY=YxYt0KIlJT1vUXS9sjPzP6dAaob3wkBU8yA69bxH1x98KgY29NOPzFC5q9aRUDL2zJvJw2nwGzGDaJueAiigIfZ7hSOmiM2cb9c%2F4LFQDLR%2BxGPne%2BGWdg%3D%3D; synct=1739063799.959; syncd=-7808",
        "Origin": "https://www.qimai.cn",
        "User-Agent": "",
    }
    url = "https://api.qimai.cn/rank/offline"
    params = {
        "status": "3",
        "date": "2025-02-08",
        "sdate": "2025-02-08",
        "edate": "2025-02-08",
        "country": "cn",
        "genre": "36",
        "option": "4",
        "page": "1"
    }

    def __init__(self, date, num_days=1):
        self.num_days = num_days
        self.start_date = date if self.is_valid_date_format(date) else self.get_current_date()
        self.date_list = self.generate_date_list()

    @staticmethod
    def is_valid_date_format(date_str):
        # 先用正则表达式校验格式
        date_regex = r"^\d{4}-\d{2}-\d{2}$"
        if not re.match(date_regex, date_str):
            return False

        # 再用 datetime 校验日期有效性
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    @staticmethod
    def get_current_date():
        # 获取当前日期
        print('时间不符合格式，请输入正确的日期格式，如：2025-02-09。\n程序日期参数已替换成当前日期。')
        return datetime.now().strftime("%Y-%m-%d")

    def generate_date_list(self, date_format="%Y-%m-%d"):
        """生成一个日期字符串列表。"""
        date_list = []
        current_date = datetime.strptime(self.start_date, "%Y-%m-%d")

        for _ in range(self.num_days):
            date_list.append(current_date.strftime(date_format))
            current_date += timedelta(days=1)

        return date_list

    def get_analysis(self):
        # 处理加密参数
        with open('七麦逆向.js', 'r', encoding='utf-8') as f:
            js_code = f.read()
        context = execjs.compile(js_code)
        # 准备传入 js 的参数
        js_params = {
            'a': list(self.params.values()),
            's': 7808,
            'time_stamp': int(time.time() * 1000),
        }
        # 调用函数得到结果
        analysis = context.call('get_analysis', js_params)
        self.params['analysis'] = analysis

    def get_info(self):
        # 发送请求
        self.headers['User-Agent'] = UserAgent().random
        self.get_analysis()

        response = requests.get(self.url, headers=self.headers, params=self.params)
        if response.status_code == 200:
            data = response.json()
            rank_info = data['rankInfo']
            if not rank_info:
                print('该日期没有数据了，请选择其他日期')
                return None

            return rank_info

    def main(self):
        for date in self.date_list:
            self.params['date'] = self.params['sdate'] = self.params['edate'] = date
            page = 1

            info = []
            while True:
                self.params['page'] = str(page)
                rank_info = self.get_info()
                if rank_info is None:
                    break

                info.extend(rank_info)
                with open(f'result/qimai_{date}.json', 'w', encoding='utf-8') as f:
                    f.write(json.dumps(info, ensure_ascii=False) + '\n')

                print(f'{date} 日期第 {page} 页数据已保存')
                page += 1
                time.sleep(random.randit(1, 3))

            print('*' * 20 + f'{date} 日期数据保存完成！' + '*' * 20)
            time.sleep(random.randit(3, 5))


if __name__ == '__main__':
    qimai = Qimai('2025-02-08', 1)
    qimai.main()
