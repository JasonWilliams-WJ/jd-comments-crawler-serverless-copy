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
        com = DB.query("select * from task where retrys = 0  limit 1").first(as_dict = True)

        self.assertEqual(task, com)  # add assertion here

class Task_test_function2(unittest.TestCase):
    def test_request_product(self):
        url = 'https://list.jd.com/list.html?cat=652%2C828%2C842&ev=878_5094%5E&page=1'
        response = index.request_product(url)
        data = index.parse_html(response,'蓝牙耳机')
        com = []
        for item in etree.HTML(response).xpath("//li[@class='gl-item']"):
            product_item = {
                "title": " ".join(
                    [item.strip() for item in item.xpath(".//*[@class='p-name p-name-type-3']//em//text()")]),
                "price": "".join(
                    [item.strip() for item in item.xpath(".//div[@class = 'p-price']//i//text()")]).strip(),
                'sku': item.xpath("./@data-sku")[0],
                'kind': '蓝牙耳机'
            }
            if 'price' in product_item:
                product_item['price'] = float(product_item['price'])
            com.append(product_item)
        self.assertEqual(data, com)
#
#
class Task_test_function3(unittest.TestCase):
    def test_save_to_sql_db(self):
        data = [
            {'title': 'Apple AirPods Pro 主动降噪无线蓝牙耳机 适用iPhone/iPad/Apple Watch', 'price': 1799.0, 'sku': '100009691096',
             'kind': '蓝牙耳机'}]
        index.save_to_sql_db(data)
        com = DB.query('select title,price,sku,kind from goods_task where sku = 100009691096').first(as_dict = True)
        self.assertEqual(data[0],com)

if __name__ == '__main__':
    unittest.main()
