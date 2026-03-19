import time
import random


class TimeHelper:

    # 计算函数运行时间
    @staticmethod
    def func_runtime(func):
        def wapper(*args):
            start = time.time()
            result = func(*args)
            end = time.time()
            print(f"{func.__name__} 函数运行时间：{end - start:.3f}秒")
            return result

        return wapper

    # 随机休眠
    @staticmethod
    def random_sleep(func):
        def wapper(*args):
            time.sleep(random.randint(1, 3))
            return func(*args)

        return wapper




if __name__ == '__main__':
    @TimeHelper.func_runtime
    def test():
        sum = 1
        for i in range(100000000):
            sum += i
        return sum


    res = test()
    print(res)
