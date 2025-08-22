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
    'User-Agent': 'User-Agent:Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; en) Presto/2.8.131 Version/11.11',
    'X-Requested-With': 'XMLHttpRequest',
    'Reference': 'www.jd.com'
}
DB = SqlClient(dialect='mysql', host='cdb-oasqez4f.gz.tencentcdb.com',
               port='10139',
               user='spider',
               password='G&6R9dqug2$Z*s8N',
               database='jd_with_comment'
               )


class Task_test_function1(unittest.TestCase):
    def test_get_task(self):
        task = index.get_task()
        print(task)
        com = DB.query("select * from goods_task where tags_retrys = 0  limit 1").first(as_dict=True)

        self.assertEqual(task, com)  # add assertion here


class Task_test_function2(unittest.TestCase):
    def test_request_product(self):
        sku = 100006028864
        response = index.request_product_details(sku)
        data = index.parse_html(response)
        title = (etree.HTML(response).xpath("//a[@clstag='shangpin|keycount|product|dianpuname1']/@title"))
        title = str(title[0])
        # 商家地址
        sit = etree.HTML(response).xpath("//a[@clstag='shangpin|keycount|product|dianpuname1']/@href")
        list = ['https:', sit[0]]
        adress = ''.join(list)
        info = []
        for item in etree.HTML(response).xpath("//div[@class='p-parameter']//li"):
            info.append("".join(item.xpath(".//text()")).strip())
        infos = ",".join(info)
        desc = ",".join(
            [i for i in [i.strip() for i in etree.HTML(response).xpath("//div[@class='Ptable']//text()")] if
             i]).replace(
            ",正在加载中，请稍候...", "")  # 规格包装
        choose_attrs = ",".join(
            [i for i in [i.strip() for i in etree.HTML(response).xpath("//div[@id='choose-attrs']//text()")] if
             i])  # 商品种类
        com = {
            'shopname': title,
            'shophref': adress,
            'info': infos,
            'desc_sor': desc,
            'choose_attrs': choose_attrs
        }
        self.assertEqual(data, com)


class Task_test_function3(unittest.TestCase):
    def test_save_to_sql_db(self):
        data = {'shopname': '荣耀京东自营旗舰店', 'shophref': 'https://honor.jd.com',
                'info': '品牌： 荣耀亲选,商品名称：荣耀亲选CE79,商品编号：100007528825,商品毛重：180.00g,商品产地：中国大陆,连接类型：无线，蓝牙,佩戴方式：真无线,类别：蓝牙耳机',
                'desc_sor': '主体,型号,CE79,翻新类型,全新,颜色,白色,耳机规格,防尘性能,IP4X,接口,Type-C,防水等级,IPX4,线控功能,无线控,音频接口,无,阻抗,16Ω,频响范围,20~20kHz,声压,100dB,产品净重（kg）,0.047',
                'choose_attrs': '已选择', 'sku': '100007528825', 'price': '139.00',
                'title': '荣耀亲选X1 真无线蓝牙耳机 迷你入耳式低延迟 手机音乐游戏运动耳机TWS 通话降噪 适配华为苹果手机 Earbuds', 'kind': '蓝牙耳机',
                'comment_count': '20万+', 'show_count': 500, 'video_count': '800+', 'after_count': '2300+',
                'good_count': '5.2万+', 'general_count': '1500+', 'poor_count': '1200+', 'maxpage': 100}
        com = DB.query('select * from goods where sku = 100009691096').first(as_dict=True)
        self.assertEqual(data, com)


if __name__ == '__main__':
    unittest.main()
