#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Name   : selenium新建文件夹.py
Author      : wzw
Date Created: 2025/2/2
Description : 控制浏览器操作网站，完成系列动作
"""

import os.path
import time
import base64
import random
import ddddocr
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.action_chains import ActionChains
import cv2
import numpy as np
from PIL import Image, ImageEnhance


class LoginPage:

    def __init__(self, name='super_admin', password='www.github.com'):
        self.driver = webdriver.Chrome()
        self.login_url = 'https://yantuocode.cn/auth/login'
        self.wait_obj = WebDriverWait(self.driver, 10)
        self.name = name
        self.password = password
        # 初始化 ddddocr
        self.ocr = ddddocr.DdddOcr()

    def login(self):
        self.driver.get(self.login_url)
        inputs = self.wait_obj.until(
            EC.presence_of_all_elements_located((By.XPATH, "//input['@class=el-input__inner']"))
        )
        name_input = inputs[0]
        password_input = inputs[1]
        captch_input = inputs[2]

        name_input.send_keys(self.name)
        password_input.send_keys(self.password)
        time.sleep(random.randint(1, 3))

        count = self.input_captcha(captch_input)
        if count == -1:
            print('验证码输入错误次数过多，请重新进行登录尝试')
            return False

        return True

    @staticmethod
    def preprocess_image(image_data):
        """图像预处理步骤：灰度化、二值化、去噪、膨胀、对比度增强"""
        # 读取 二进制图像数据 为 OpenCV 格式（numpy 数组）
        np_arr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)  # 读取彩色图像

        # 步骤 1：灰度化
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 步骤 2：增强图像对比度和亮度
        pil_image = Image.fromarray(gray_image)
        enhancer = ImageEnhance.Contrast(pil_image)
        enhanced_image = np.array(enhancer.enhance(2))  # 增强对比度
        enhanced_image = cv2.convertScaleAbs(enhanced_image, alpha=1.1, beta=30)  # 微调亮度和对比度

        # 步骤 3：自适应二值化处理
        binary_image = cv2.adaptiveThreshold(
            enhanced_image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

        # 步骤 4：去噪 - 使用形态学操作去噪
        kernel = np.ones((2, 2), np.uint8)  # 使用较小的核
        cleaned_image = cv2.morphologyEx(binary_image, cv2.MORPH_OPEN, kernel)

        # 步骤 5：膨胀操作增强字符连通性
        dilated_image = cv2.dilate(cleaned_image, kernel, iterations=1)

        # 确保图像为 uint8 类型
        dilated_image = np.uint8(dilated_image)
        # 转换为 PIL 图像
        pil_img = Image.fromarray(dilated_image)
        return pil_img

    def parse_captcha(self, image_data):
        # 使用 ddddocr 进行验证码识别
        result = self.ocr.classification(image_data)
        print(f'识别验证码：{result}')
        return result

    def get_captcha(self):
        captcha_base64 = self.wait_obj.until(
            EC.presence_of_all_elements_located((By.XPATH, "//img[@class='el-image__inner']"))
        )[-1]
        captcha_base64 = captcha_base64.get_attribute('src')
        captcha_base64 = captcha_base64.split(',')[-1]
        # 将Base64字符串解码为二进制数据
        image_data = base64.b64decode(captcha_base64)
        return image_data

    def input_captcha(self, captch_input):
        count = 0
        max_retries = 10  # 最多重试 10 次

        # 进行登录尝试，最多 10 次
        while count < max_retries:
            # 先尝试清除旧的验证码错误提示
            error_messages = self.driver.find_elements(By.XPATH,
                                                       "//div[starts-with(@id, 'notification_')]")
            for error in error_messages:
                self.driver.execute_script("arguments[0].remove();", error)  # 直接从 DOM 删除
            time.sleep(1)  # 等待页面刷新

            captch_input.clear()  # 清空输入框，避免验证码叠加
            image_data = self.get_captcha()
            # processed_image = self.preprocess_image(image_data)
            # captch = self.parse_captcha(processed_image)
            captch = self.parse_captcha(image_data)

            # 验证码长度不为5说明识别错误，点击换一个验证码
            for i in range(10):
                if len(captch) == 5:
                    break
                captcha_image = self.wait_obj.until(
                    EC.presence_of_all_elements_located((By.XPATH, "//div[@class='el-image']"))
                )[-1]
                captcha_image.click()
                time.sleep(0.5)

                image_data = self.get_captcha()
                # processed_image = self.preprocess_image(image_data)
                print(f'验证码识别错误，重新识别第 {i + 1} 次')
                # captch = self.parse_captcha(processed_image)
                captch = self.parse_captcha(image_data)

            captch_input.send_keys(captch)
            login_button = self.driver.find_element(By.XPATH, "//button")
            login_button.click()
            print(f'尝试登录（第 {count + 1} 次）')

            # 检测新的验证码错误提示（最多等待 3 秒）
            try:
                WebDriverWait(self.driver, 3).until(
                    EC.presence_of_element_located(
                        (By.XPATH, "//div[starts-with(@id, 'notification_')]//p[contains(text(),'验证码错误')]"))
                )
                print("验证码错误，进行重试")
                count += 1
            except:
                print("验证码正确，登录成功！！！")
                # 删除登录成功提示消息
                error_messages = self.driver.find_elements(By.XPATH,
                                                           "//div[starts-with(@id, 'notification_')]")
                for error in error_messages:
                    self.driver.execute_script("arguments[0].remove();", error)  # 直接从 DOM 删除
                return count  # 登录成功，返回重试次数

        print("超过最大重试次数，登录失败")
        return -1  # 失败时返回 -1


class FilePage:
    def __init__(self, driver, dir_path):
        self.driver = driver
        self.dir_path = dir_path

    def enter_page(self):
        self.driver.maximize_window()

        retries = 3
        for i in range(retries):
            try:
                entrance = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//div[@class='el-dropdown']"))
                )
                actions = ActionChains(self.driver)
                time.sleep(random.randint(1, 3))
                actions.move_to_element(entrance).perform()
                break  # 如果成功，跳出循环
            except StaleElementReferenceException:
                if i == retries - 1:
                    raise  # 如果重试次数用完，抛出异常
                time.sleep(1)  # 等待 1 秒后重试

        # 等待子菜单项加载
        backend_entrance = WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//ul[@role='menu']/li[2]"))
        )
        time.sleep(random.randint(1, 3))
        backend_entrance.click()
        print("进入后台管理页面")
        time.sleep(3)

    def open_folder(self):
        retries = 3
        for i in range(retries):
            try:
                entrance = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//ul[@role='menubar']/li[4]"))
                )
                actions = ActionChains(self.driver)
                actions.move_to_element(entrance).perform()
                entrance.click()
                break  # 如果成功，跳出循环
            except StaleElementReferenceException:
                if i == retries - 1:
                    raise  # 如果重试次数用完，抛出异常
                time.sleep(1)  # 等待 1 秒后重试

        folder_entrance = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[text()='目录编辑']"))
        )
        time.sleep(random.randint(1, 3))
        folder_entrance.click()
        print("进入题单编辑页面")
        time.sleep(5)

    def create_folder(self, folder_name, full_path, type_mode):
        create_button = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[text()='新增']"))
        )
        time.sleep(random.uniform(1, 3))
        create_button.click()

        folder_name_input = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//input[@placeholder='请输入名称']"))
        )
        folder_name_input.send_keys(folder_name)

        type_choice = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[text()='请选择类型']"))
        )
        type_choice.click()

        type_option = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, f"//span[text()='{type_mode}']"))
        )
        time.sleep(random.uniform(1, 3))
        type_option.click()

        # 选择完整路径的父级
        path_parts = full_path.split(os.sep)
        path_parts.insert(0, '课后作业')
        path_parts.insert(0, '燕雀教育')
        path_parts.remove('.')
        print(path_parts)
        for i, part in enumerate(path_parts):
            if part:
                xpath = f"//span[text()='{part}']/.." if i < len(
                    path_parts) - 1 else f"//span[text()='{part}']/preceding-sibling::label"
                folder_option = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, xpath))
                )
                time.sleep(random.uniform(1, 2))
                folder_option.click()

        confirm_button = WebDriverWait(self.driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[text()='确 定']"))
        )
        confirm_button.click()
        print(f"创建 {folder_name} 成功，路径为 {full_path}，类型为 {type_mode}")
        time.sleep(1)

    def traverse_and_create(self, current_path, base_path):
        relative_path = os.path.relpath(current_path, base_path)
        folder_name = os.path.basename(current_path)

        # 计算父级目录路径，不包含当前文件夹
        parent_path = os.path.dirname(relative_path) if relative_path != "." else ""

        if relative_path != ".":
            self.create_folder(folder_name, parent_path, "文件夹")

        for item in os.listdir(current_path):
            item_path = os.path.join(current_path, item)

            if os.path.isdir(item_path):
                self.traverse_and_create(item_path, base_path)

            elif os.path.isfile(item_path) and item.endswith(".json"):
                file_name = os.path.splitext(item)[0]
                self.create_folder(file_name, relative_path, "文件")

    def load_folder_list(self):
        if not os.path.exists(self.dir_path):
            print(f"目录 {self.dir_path} 不存在")
            return
        self.traverse_and_create(self.dir_path, self.dir_path)

    def main(self):
        file_page.enter_page()
        file_page.open_folder()
        file_page.load_folder_list()


if __name__ == '__main__':
    login = LoginPage()
    if login.login():
        dir_path = r"D:\ComputerScience\Python\temp\OJ_data\processed_data\OJ\燕雀教育\课后作业"
        file_page = FilePage(login.driver, dir_path)
        file_page.main()
    time.sleep(10)
    login.driver.quit()
    print("程序结束")
