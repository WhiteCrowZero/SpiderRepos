# 1. 网络层
import asyncio
import requests
import requests_go

# 2. 工具层
import json
import time
import uuid
import random
import hashlib
import logging

# 3. 自定义模块
from a_config_set import Config
from a_fetch_curl import DeviceMaker
from a_log_utils import setup_logger
from a_config_params import JA3_CONFIGS, COUNTRY_CONFIG

"""
3. to_kafka
4. r5
5. run

-------------------------------------

自动化速度和人的速度，延迟应该多少合适，是因为自动化的原因，超时错误
不定轨迹的滑块验证码一般怎么处理
验证码的问题，验证码过了也没法继续，进一步排查原因
延迟还是不自然，太快了，没有到我设定的秒数
CLASH设置流量上限，总是卡顿
输出等待过验证码info
"""

# 创建配置对象
setting = Config()

# 设置日志
import os

module_name = os.path.splitext(os.path.basename(__file__))[0]
setup_logger(
    level=logging.INFO,
    log_dir="./a_logs",
    log_filename=f'temu_{module_name}.log'
)
logger = logging.getLogger(module_name)


class Temu():
    send = 0
    err_count = 0

    def __init__(self, country_code, cookies, headers):
        # 基础参数
        self.cookies, self.headers = cookies, headers
        self.dt = time.strftime("%Y-%m-%d")

        # 网络会话配置
        self._setup_ja3_session()

        # 国家相关配置
        self._setup_country_config(country_code)

        # 标识参数
        self._setup_ids()

        # 更新cookie, headers
        self._update_cookie_headers()

    def _setup_ja3_session(self):
        """配置随机JA3指纹和TLS会话"""
        self.__ja3_config = random.choice(JA3_CONFIGS)
        self.tls_config = requests_go.tls_config.to_tls_config(self.__ja3_config)
        self.session = requests_go.session()

    def _setup_country_config(self, country_code):
        """处理国家相关配置"""
        # 获取国家配置
        self.country_config = COUNTRY_CONFIG[country_code]

        # 设置关键参数
        self.country_en = self.country_config['country_en']
        self.base_url = self.country_config['url']

    def _setup_time_parameters(self):
        """生成时间相关参数"""
        current_time = int(time.time() * 1000)
        offset = 40 * random.randint(100, 1000)

        self.server_time = str(current_time)
        self.first_time = str(current_time - offset)
        self.cur_time = str(int(self.first_time) + random.randint(100, 1000))

    def _setup_ids(self):
        """生成各种标识ID"""
        # 使用属性字典避免重复代码
        self.ids = {
            'listid': uuid.uuid4().hex,
            'pagelistid': uuid.uuid4().hex,
            'apiuid': self.cookies.get('api_uid')
        }

    def _update_cookie_headers(self):
        """根据前面的配置，更新 cookies, headers 相关参数"""
        # 统一处理headers大小写
        header_keys = {
            'User-Agent': 'ua',
            'Referer': 'referer'
        }
        for key, attr in header_keys.items():
            setattr(self, attr, self.headers.get(key) or self.headers.get(key.lower()))

        # 特殊cookie字段
        self.cookies.update({
            'region': self.country_config['region'],
            'currency': self.country_config['currency']
        })
        self._nano_fp = self.cookies.get('_nano_fp')

    def anti_shop(self, count, page, host='127.0.0.1', port=8981):
        # 时间参数
        self._setup_time_parameters()

        response = requests.post(
            "http://" + host + ":" + str(port) + "/anti",
            json={
                "href": self.headers['referer'],
                "userAgent": self.headers['user-agent'],
                'referer': self.headers['referer'],
                'api_uid': self.cookies['api_uid'],
                'nano': self.cookies['_nano_fp'] if '_nano_fp' in self.cookies else '',
                'count': count,
                'page': page,
                'server_time': self.server_time,
                'first_time': self.first_time,
                'cur_time': self.cur_time
            }, timeout=3
        )
        at = response.json()["data"]["at"]
        return at

    def r5(self, task, n, all_good_id, size, filterItems, sort):
        scene = task['scene']
        if scene == 'opt_recommend':
            limit_ = 1150
        else:
            limit_ = 2000

        total = task['total']
        if len(all_good_id) + total > limit_:
            return

        optid = task["opt_id_2"]
        md = hashlib.md5((self.dt + str(optid)).encode('utf-8')).hexdigest()

        ks = list(task.keys())
        if 'listid' in ks:
            listid = task['listid']
        else:
            listid = md[0:4] + hashlib.md5(filterItems.encode('utf-8')).hexdigest()[0:4] + str(optid)
            task['listid'] = listid

        json_data = {
            "page_size": size,
            "offset": str(len(all_good_id) + total),
            "scene": scene,
            "list_id": listid,
            "offline": True,
            "opt_id": optid,
            "filter_items": filterItems
        }
        url = self.base_url + 'api/poppy/v1/find_sim?scene=subscribe_sold_out_similar'

        anti_content = self.anti_shop(4 + n, n, port=8981)
        self.headers['anti-content'] = anti_content
        ks = list(self.headers.keys())
        for k in ks:
            if k.startswith(':'):
                self.headers.pop(k, '')

        try:
            response = self.session.post(
                url=url,
                headers=self.headers,
                cookies=self.cookies,
                timeout=3,
                verify=False,
                json=json_data,
                proxies={
                    'https': 'http://127.0.0.1:7890'
                }
            )

            jj = response.json()
            if 'verify_auth_token' in jj.keys():
                verify_auth_token_ = jj['verify_auth_token']
                logger.warning(f'verify_auth_token >> {verify_auth_token_}')

                if jj['error_code'] == 40002:
                    logger.error(f"40002 异常 回推 结束")
                    task['total'] = total + len(all_good_id)
                    setting.redis_main.rpush(f"temu_cate_tasks_{setting.db_name}_{self.country_en.lower()}",
                                             json.dumps(task))
                    return -1

                elif jj['error_code'] == 54001:
                    self.headers['verifyauthtoken'] = verify_auth_token_
                    self.cookies['verifyAuthToken'] = verify_auth_token_
                    logger.warning(f'遇到验证码：{jj}')
                    # 文龙过验证
                    headers = self.headers
                    headers['cookie'] = "; ".join(f"{key}={value}" for key, value in self.cookies.items())
                    res = requests.post(
                        "http://43.134.240.63:30200/verify",
                        json={"headers": headers},
                        proxies={'http': None, 'https': None},
                        verify=False
                    )
                    res = res.json()
                    captcha_code = res.get('code')
                    if captcha_code == 200:
                        logger.info(f"通过验证码：{res}")
                    else:
                        logger.warning(f'验证码未通过：{res}')

                    '''
                    new_verify = input('滑块验证:')
                    self.headers['verifyauthtoken'] = new_verify
                    if new_verify == "0":
                       redisclient.rpush(f"temu_cate_tasks_{db_name}_{self.country.lower()}", json.dumps(task))
                       return -1
                    '''

                    result = self.r5(task, n, all_good_id, size, filterItems, sort, )
                    return result

            # print(jj)
            goods_list = jj['result']['data']['goods_list']

            if len(goods_list) in [50, 60]:
                logger.error(f'异常数据量{len(goods_list)}~~')
                task['total'] = total + len(all_good_id)
                setting.redis_main.rpush(f"temu_cate_tasks_{setting.db_name}_{self.country_en.lower()}",
                                         json.dumps(task))
                return 0

            # 入库
            x = len(all_good_id)
            all_good_id = self.to_kafka(goods_list, task, all_good_id, sort)
            xx = len(all_good_id)
            logger.info(f'{self.country_en}-第{n}个-{optid}-{filterItems}-共{xx + total}个商品')
            self.send += 1
            self.err_count = 0
            if self.send > 9:
                self.send = 0
                self.session.get(
                    url='https://www.temu.com/about-temu.html?',
                    tls_config=self.tls_config,
                    proxies={'https': 'http://127.0.0.1:7890'},
                    cookies=self.cookies,
                    headers=self.headers,
                    timeout=3,
                    verify=False)

            if xx - x < size / 2:  # 商品不再增加
                logger.info(f'{self.country_en}-第{n}个任务-{optid}-{filterItems}-共{xx + total}个商品,结束')
                return
            else:
                time.sleep(2)
                a = self.r5(task, n, all_good_id, size, filterItems, sort)
                return a

        except Exception as e:
            if 'HTTPSConnectionPool' in str(e) or 'Connection ' in str(e):
                logger.error(f'{self.country_en}-第{n}个任务-重试-代理错误')
                time.sleep(5)
                a = self.r5(task, n, all_good_id, size, filterItems, sort, )
                return a
            elif 'goods_list' in str(e) or 'result' in str(e) or 'comment' in str(e):
                logger.error(f'出现错误：{jj}')
                logger.info(f'{self.country_en}-第{n}个任务-{optid}-无商品，结束')
                task['total'] = total + len(all_good_id)
                setting.redis_main.rpush(f"temu_cate_tasks_{setting.db_name}_{self.country_en.lower()}",
                                         json.dumps(task))
                return 0
            else:
                logger.error(f'{self.country_en}-第{n}个任务-重试-{e}')
                logger.error(f'出现错误：{jj}')
                task['total'] = total + len(all_good_id)
                setting.redis_main.rpush(f"temu_cate_tasks_{setting.db_name}_{self.country_en.lower()}",
                                         json.dumps(task))
                return 0

    def to_kafka(self, goods_list, task, all_good_id, sort):
        '''耗时久，暂存MongoDB'''
        # 国家
        col = self.country_config['col']
        col = setting.mongo_db[col]
        opt_id = task["opt_id_2"]
        pos = len(all_good_id)
        for goods in goods_list:

            goods['country'] = self.country_en
            goods['opt_id_query'] = opt_id
            goods['crawler_time'] = time.strftime("%Y-%m-%d %H:%M:%S")  # 爬取时间,
            goods['pos'] = pos
            goods['sort'] = sort
            goods['route'] = task['route'] + '_' + setting.user_name
            goods['opt_id_2'] = opt_id
            goods['batch'] = time.strftime("%Y-%m-%d")
            goods['source'] = 'cate'
            try:
                goods.update(goods["data"])
            except:
                pass
            try:
                goods.update(goods["price_info"])
            except:
                pass
            try:
                goods['goods_id'] = str(goods['goods_id']).replace('.0', '')
            except:
                goods['goods_id'] = str(goods['data']['goods_id']).replace('.0', '')
            try:
                goods['mall_id'] = str(goods['mall_id']).replace('.0', '')
            except:
                pass
            try:
                goods['opt_id'] = str(goods['opt_id']).replace('.0', '')
            except:
                goods['opt_id'] = ''
            try:
                goods["sales"] = goods["sales_tip_text"][0].replace(",", '')
            except:
                goods["sales"] = 0
            try:
                goods.update(goods["comment"])
            except:
                goods['comment'] = -1
            setting.kafka_client.produce("retailers_online_temu_list", json.dumps(goods))

            pos += 1
            try:
                goods_id = goods["goods_id"]
                if goods_id not in all_good_id:  # 目前共有去重商品数量
                    all_good_id.add(goods["goods_id"])
            except:
                continue

        col.insert_many(goods_list)
        return all_good_id


def run(a, cookies, headers):
    temu = Temu(a, cookies, headers)
    counter = 1

    while True:
        try:
            if temu.err_count == 2:
                temu.session.get(
                    url='https://www.temu.com/about-temu.html?',
                    tls_config=temu.tls_config,
                    proxies={'https': 'http://127.0.0.1:7890'},
                    cookies=temu.cookies,
                    headers=temu.headers,
                    timeout=3,
                    verify=False
                )
                temu.send = 0
        except:
            logger.error('about error，请求其他页面也失败')
            continue

        if temu.err_count >= 15:
            break
        tasks_key = f"temu_cate_tasks_{setting.db_name}_{temu.country_en.lower()}"
        logger.info(f"{temu.country_en} 剩余任务>" + str(setting.redis_main.llen(tasks_key)))

        task = setting.redis_main.lpop(tasks_key)
        task = json.loads(task.decode())
        size = task['size']
        opt_id2 = task["opt_id_2"]
        filterItems = task["filterItems"]
        sort = task["sort"]
        logger.info(f'{temu.country_en} 第{counter}个任务-{opt_id2}')
        counter += 1
        n = temu.r5(task, counter, set(), size, filterItems, sort)
        setting.kafka_client.flush()
        if n == 0:
            logger.error('异常回推~~~')
            temu.err_count += 1
        elif n == -1:
            return


async def main(country_code):
    # 生成设备
    device_maker = DeviceMaker(country_code)
    await device_maker.get_cookies_headers()

    file_id = COUNTRY_CONFIG[country_code]['country_en'].lower()
    with open(f"request_data/request_data_{file_id}.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    cookies = data["cookies"]
    headers = data["headers"]

    # 运行主程序
    run(country_code, cookies, headers)


if __name__ == '__main__':
    country_code = 10
    asyncio.run(main(country_code))
