#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : 百度指数逆向.py
Author      : wzw
Date Created: 2025/2/27
Description :
"""

import json
import execjs
import requests
from fake_useragent import UserAgent


class BaiduIndexSpider:
    def __init__(self, cookie):
        self.cookie = cookie
        self.headers = {
            'User-Agent': UserAgent().random,
            'Cookie': self.cookie
        }
        self.js_context = execjs.compile(open('百度指数逆向.js', 'r', encoding='utf-8').read())

    def get_encrypted_data(self, keyword, start_date, end_date):
        cipher_text = self.js_context.call('get_cipher_text', self.headers['User-Agent'], keyword)
        params = {
            'area': '0',
            "word": '[[{"name":"' + keyword + '","wordType":1}]]',
            'startDate': start_date,
            'endDate': end_date,
        }

        headers = self.headers.copy()
        headers['Cipher_Text'] = cipher_text
        response = requests.get('https://index.baidu.com/api/SearchApi/index', headers=headers, params=params)

        data = json.loads(response.text)
        if data['status'] == 0:
            # 下面解密的 key
            uniqid = data['data']['uniqid']

            # 概括数据
            general_data = data['data']['generalRatio'][0]
            del general_data['word']

            # 加密数据（详细的）
            encrypted_data = data['data']['userIndexes'][0]

            return uniqid, general_data, encrypted_data
        else:
            print('请求失败:', data['status'], data['message'])
            return None, None, None

    def get_decrypted_data(self, uniqid, encrypted_data):
        if uniqid and encrypted_data:
            url = "https://index.baidu.com/Interface/ptbk"
            params = {
                "uniqid": uniqid
            }
            response = requests.get(url, headers=self.headers, params=params)
            data = json.loads(response.text)

            if data['status'] == 0:
                key = data['data']
                # 解密的详细数据，包含 all, pc, wise 三部分
                decrypted_data = self.js_context.call('get_decrypted_data', key, encrypted_data)
                return decrypted_data
            else:
                print('请求失败:', data['status'], data['message'])
                return None
        else:
            print('uniqid 或 encrypted_data 为空')
            return None

    def get_index(self, keyword, start_date, end_date):
        uniqid, general_data, encrypted_data = self.get_encrypted_data(keyword, start_date, end_date)
        detail_data = self.get_decrypted_data(uniqid, encrypted_data)
        return general_data, detail_data


def show_plot(data, start, end):
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    import pandas as pd

    # 将字符串转换为数值类型（统一转换为 float）
    for key in data:
        data[key] = list(map(float, data[key]))

    # 标准化起止日期，保证精度在天
    start_date = pd.to_datetime(start).normalize()
    end_date = pd.to_datetime(end).normalize()

    # 假设每个数据点对应一天，生成日期序列
    dates = pd.date_range(start=start_date, periods=len(data['all']), freq='D')

    fig, ax = plt.subplots(figsize=(12, 6))
    ax.plot(dates, data['all'], label='all')
    ax.plot(dates, data['pc'], label='pc')
    ax.plot(dates, data['wise'], label='wise')

    # 使用 AutoDateLocator 自适应刻度，同时重定义间隔，确保最小单位为天
    locator = mdates.AutoDateLocator(minticks=3, maxticks=12, interval_multiples=True)
    locator.intervald = {
        mdates.DAILY: [1, 2, 3, 4, 5, 6, 7],  # 最小单位：天（可选1天、2天、...7天）
        mdates.WEEKLY: [1],
        mdates.MONTHLY: [1],
        mdates.YEARLY: [1]
    }
    formatter = mdates.DateFormatter('%Y-%m-%d')
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(formatter)

    ax.set_xlabel('Date')
    ax.set_ylabel('Data Value')
    ax.set_title(f'Data Trend from {start_date.strftime("%Y-%m-%d")} to {end_date.strftime("%Y-%m-%d")}')
    ax.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()



if __name__ == '__main__':
    cookie = 'BAIDUID=5822A101B93150386925BFEE8CE33409:FG=1; BIDUPSID=5822A101B93150386925BFEE8CE33409; PSTM=1729861687; BAIDUID_BFESS=5822A101B93150386925BFEE8CE33409:FG=1; BAIDU_WISE_UID=wapp_1730766604657_370; __bid_n=19315b2de1305764232d57; jsdk-uuid=264384bb-4b1b-413e-8f55-076127db1df6; H_PS_PSSID=60276_61027_61618_61985; H_WISE_SIDS=62034_62113_62130_62184_62187_62182; H_WISE_SIDS_BFESS=62034_62113_62130_62184_62187_62182; BDUSS=JmYmhUZGpub3owUUNzanltcnV-eVN2NFVNMW9BcHRzfng0MDNRMDhXdHB0ZVpuRVFBQUFBJCQAAAAAAQAAAAEAAAC9KOqPemVyb3doaXRlMDcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGkov2dpKL9nOX; Hm_lvt_d101ea4d2a5c67dab98251f0b5de24dc=1741239821; ZFY=5I45wBlOjtzLXmTixfMa6BZbBv6nA:BA2I1M4PfGZ0OY:C; bdindexid=odmp2gu05ln0k3incusqbp2m82; SIGNIN_UC=70a2711cf1d3d9b1a82d2f87d633bd8a049205509662YCcFZqcDn%2F6CuqWlw%2FLVUBkJN1jOQJwRaJMixtqNcqC1VYVMvXQo%2BWfzoktVj%2FTB%2FFRX7ZwdnkLpcSZtzdK%2BVyGOTJNQvtBV23SAntlZV%2BqaFrGFYwy0aYeF0kaKPb22E3dFkTRKhGGX0EXjo58O9FC5oTO4fraG1p3igaQEO6WiHBEVf5Fu8Y3TEDt6EK7gWSaLFOBuBdKW05Biq2xO8En4VdLvYoVjv0Ro%2FERAH49YpenbQ%2FCthz1o2Esg8rrXDvcOiEt53ltNkj75%2FBTZA%3D%3D43195679813339963305877530197853; __cas__rn__=492055096; __cas__st__212=9b4d8a679f7bc13b6e9961ae2c463d299c7b1f4b883cf2a7b71079bab1fd2e851a3d290acdfc5a88dd2e7036; __cas__id__212=59926516; CPTK_212=1646165152; CPID_212=59926516; BDUSS_BFESS=JmYmhUZGpub3owUUNzanltcnV-eVN2NFVNMW9BcHRzfng0MDNRMDhXdHB0ZVpuRVFBQUFBJCQAAAAAAQAAAAEAAAC9KOqPemVyb3doaXRlMDcAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGkov2dpKL9nOX; ab_sr=1.0.1_MTk5NzgzNGUxY2M3YjVjMGMyNzkwMTAwNmFmNDJiNzNkZjNjMGE2YTBjNTEwOGUxMWYwZDllMmI2Yjc1NTNlY2MzOWU3NDlhMThhYzk4MDhjYjkwOTFlZTgwOTMxZjhhYzNkZjNjZTQwM2Y5YzlmYWEyN2MxNTU5OGQ5NWUwYjAxZWE2NzA3NmJkMDQ1M2U5ODExOWFjZGZkZTVjMzdiNjcwODRhNjBjOTEzN2FlNmMwM2RjZGIzZDhmYjgyYTdlMjg0ODBmY2MxZGRhMjc3MzI3NWY0YTE4MDgyMWYzNGU=; RT="z=1&dm=baidu.com&si=a52ceea8-aace-41bc-9c7b-ca0fd79e2414&ss=m8a77olk&sl=1f&tt=3azvn&bcn=https%3A%2F%2Ffclog.baidu.com%2Flog%2Fweirwood%3Ftype%3Dperf&ld=84x93"'
    spider = BaiduIndexSpider(cookie)

    start = '2023-01-01'
    end = '2024-12-31'
    general_data, detail_data = spider.get_index('python', start, end)

    print(general_data)
    print(detail_data)
    show_plot(detail_data, start, end)
