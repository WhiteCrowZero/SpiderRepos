import requests
import json
from fake_useragent import UserAgent
import execjs


class WuKuang:
    def __init__(self):
        self.index_url = "https://ec.minmetals.com.cn/logonAction.do"
        self.first_url = "https://ec.minmetals.com.cn/open/homepage/public"
        self.second_url = "https://ec.minmetals.com.cn/open/homepage/zbs/by-lx-page"
        self.ua = UserAgent().random
        self.cookies = self._set_cookies()

    def _set_cookies(self):
        headers = {
            "User-Agent": self.ua,
        }
        response = requests.get(self.index_url, headers=headers)
        cookies = response.cookies.get_dict()
        # print(cookies)
        return cookies

    def _get_publicKey(self):
        headers = {
            "Content-Length": "0",
            "User-Agent": self.ua,
        }
        response = requests.get(self.first_url, headers=headers, cookies=self.cookies)
        return response.text

    def _get_encrypt_param(self, page, publicKey):
        with open('五矿参数逆向.js', 'r', encoding='utf-8') as f:
            js_code = f.read()
        js_context = execjs.compile(js_code)
        encrypt_param = js_context.call('get_encrypt_param', page, publicKey)
        return encrypt_param

    def get_data(self, page):
        publicKey = self._get_publicKey()
        # print(publicKey)
        encrypt_param = self._get_encrypt_param(page, publicKey)
        # print(encrypt_param)
        data = {
            "param": encrypt_param,
        }
        data = json.dumps(data, separators=(',', ':'))
        return data

    def main(self, page):
        headers = {
            "Content-Type": "application/json",
            "User-Agent": self.ua,
        }
        data = self.get_data(page)
        response = requests.post(self.second_url, headers=headers, cookies=self.cookies, data=data)
        print(response.text)
        print(response)
        return response.text


if __name__ == '__main__':
    wk = WuKuang()
    wk.main(1)
