import os


class WebHelper:
    # 代理IP的地址，clash一般为'http://127.0.0.1:7897'
    HTTP_PROXY = 'http://127.0.0.1:7897'
    HTTPS_PROXY = 'http://127.0.0.1:7897'

    @staticmethod
    def web_proxy(func):
        def wapper(*args, **kwargs):
            try:
                # 设置代理网络
                os.environ['HTTP_PROXY'] = WebHelper.HTTP_PROXY
                os.environ['HTTPS_PROXY'] = WebHelper.HTTPS_PROXY
                # 在代理网络下运行程序
                result = func(*args, **kwargs)
                # 运行完毕后，关闭代理网络
                os.environ.pop('HTTP_PROXY', None)
                os.environ.pop('HTTPS_PROXY', None)
                return result
            except Exception as e:
                return e

        return wapper
