# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter
import os
import pymongo


class QingTingPipeline:
    def process_item(self, item, spider):
        type_ = item.get('type')

        if type_ == 'text':
            mongo_client = pymongo.MongoClient()
            collection = mongo_client['spider_test']['qingting']
            del item['type']
            collection.insert_one(item)
            print('数据插入成功:', item.get('title'))

        elif type_ == 'image':
            save_dir_path = os.path.join(os.getcwd(), 'download_images')
            if not os.path.exists(save_dir_path):
                os.mkdir(save_dir_path)
            image_name = item.get('name')
            save_path = os.path.join(save_dir_path, image_name)
            with open(save_path, 'wb') as f:
                f.write(item.get('image'))
            print("图片保存成功: ", image_name)

        else:
            print('数据不合规，未保存')

        # return item   # 这里日志输出的信息太多了，就直接返回 None 了
        return None
