import unittest
import requests
from bs4 import BeautifulSoup
from lxml import etree

import index

from sql_client.sqlalchemy import SqlClient


headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Cookie': '__jdu=16207494253251603188937; shshshfpa=0c76abe4-0ca9-68db-c777-7e1b9f42b427-1620749428; shshshfpb=wZCPrtg98x6LxrfPF5Mj3%20w%3D%3D; unpl=V2_ZzNtbRFQQEVwW05Vex0LAmJREVgRAxRHfA8UB30RXVBjVhFaclRCFnUUR1JnGl4UZgsZXkFcRhFFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBZ0DkNcfhpYB2QHElpDVUMcfABEUkspWzVXMxFVRlNFEEUJdlVLWwhZZQIRXENRDhVyC0dSfhFZBmMBEVlCUEIXdQFPXHkfbARXAA%3d%3d; __jdv=76161171|haosou-search|t_262767352_haosousearch|cpc|5512151796_0_b62a4b9015f64c24befc86cb790d5d26|1627003365877; pinId=AIuYbI7lgdP-0yZ8by2f6A; pin=jd_cfTJioePtUwf; unick=jd_cfTJioePtUwf; _tp=cqeUpCajKXo7M9iZmAsdiw%3D%3D; _pst=jd_cfTJioePtUwf; PCSYCityID=CN_350000_350200_350203; areaId=16; ipLoc-djd=16-1315-1316-0; TrackID=164E2Y582LTdjg1RKLYeK9W9ciXAW9gPP-sQSbNk2sq_vgUnFfASVXjostKMb9ku3JXffqkELZFV6HGgzgwmTTLzsF0edYWDzJ1JzP55l9FA; user-key=b28811a7-4efc-4015-bae0-c505ebb00f05; __jda=122270672.16207494253251603188937.1620749425.1628280496.1628287786.30; __jdc=122270672; shshshfp=732f3a64f9759f035f725a466a67d384; __jdb=122270672.17.16207494253251603188937|30.1628287786; shshshsID=3a00b643b8879f9fec05ad24067079fa_7_1628288520064; 3AB9D23F7A4B3C9B=CIW7QN2KG4Z2EDTD3DCT74N5UACFFGGRXDAOQQKKK4OG4ZQSAU63KCHUT7NTCIPIPW32PZUMNTOVOJC3YOYWGHAMZA',
        'Host': 'list.jd.com',
        'Pragma': 'no-cache',
        'Referer': 'https://search.jd.com/Search?keyword=%E6%97%A0%E7%BA%BF%E8%80%B3%E6%9C%BA&wq=%E6%97%A0%E7%BA%BF%E8%80%B3%E6%9C%BA&page=7&s=151&click=0',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent':     'User-Agent:Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; en) Presto/2.8.131 Version/11.11',
        'X-Requested-With': 'XMLHttpRequest',
        'Reference': 'www.jd.com'
    }
DB=SqlClient(dialect='mysql',host= 'cdb-oasqez4f.gz.tencentcdb.com',
                       port= '10139',
                       user='spider',
                       password='G&6R9dqug2$Z*s8N',
                       database='jd_with_comment'
                       )

class Task_test_function1(unittest.TestCase):
    def test_get_task(self):
        task = index.get_task()
        print(task)
        com = DB.query("select * from comment_task where comment_retrys = 0 limit 1").first(as_dict = True)
        self.assertEqual(task, com)  # add assertion here

class Task_test_function2(unittest.TestCase):
    def test_request_product(self):
        sku = 100006028864
        response = index.request_comments(sku,0)
        data = index.comment_get(response,sku)
        com = []
        for item in response['comments']:
            try:
                imageCount = item['imageCount']  # 图片数
            except:
                imageCount = ""
            try:
                video = len(item["videos"])  # 视频数video
            except:
                video = ""
            try:
                afterUserCommentcontent = item['afterUserComment']['content']  # 追评
                created = item['afterUserComment']['created']  # 追评时间
            except:
                afterUserCommentcontent = ""
                created = ''
            if item['plusAvailable'] == 201:  # 判断是不是会员
                plus = "是"
            else:
                plus = "否"
            dicomment = {
                'sku': sku,
                'nickname': item['nickname'],
                'creation_time': item['creationTime'],
                'content': item['content'],
                'useful_vote_count': item['usefulVoteCount'],
                'reply_count': item['replyCount'],
                'score': item['score'],
                'plus_available': plus,
                'image_count': imageCount,
                'video': video,
                'after_user_comment_count': afterUserCommentcontent,
                'after_user_comment_created': created
            }
            com.append(dicomment)
        self.assertEqual(data, com)
#
#
class Task_test_function3(unittest.TestCase):
    def test_save_to_sql_db(self):
        data = {'sku': '100006028864', 'nickname': '朱***丶', 'creation_time': '2020-03-31 23:10:02', 'content': '这款小米蓝牙耳机和我的小米手机真的十分地匹配，完全就是一体的，可以在手机中查看到这款蓝牙耳机的剩余电量，而且续航能力十分强大，用了一天也就才消耗10%左右的电，音质非常的好，而且舒适度也十分的完美，几乎不会对耳朵造成损害，做工也很精致很喜欢，非常满意', 'useful_vote_count': 70, 'reply_count': 50, 'score': 5, 'plus_available': '是', 'image_count': 9, 'video': '', 'after_user_comment_count': '', 'after_user_comment_created': ''}

        # index.save_to_sql_db(data)
        com = DB.query('select * from comments where sku = 100006028864 limit 1').first(as_dict = True)
        self.assertEqual(data,com)

if __name__ == '__main__':
    unittest.main()
