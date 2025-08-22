"""
获取京东商品数据
"""
# ----- 依赖 -----
# 标准库
import time
import random
import os

# 第三方库
import requests
from lxml import etree
from bs4 import BeautifulSoup
#自建库
from sql_client.sqlalchemy import SqlClient



# ----- 全局变量 ----

# 通过识别云函数默认环境变量判断是否为本地
# 注意云端要环境变量传入STAGE
if not os.environ.get('STAGE'):
    # 本地环境下读取本地.env文件配置的环境变量
    from environs import Env
    # Env.read_env()
    env = Env()
    env.read_env()
    DB = SqlClient(dialect='mysql', host=env("HOST"),port=env("PORT"),user=env("USER"),password=env("PASSWORD"),database=env("DATABASE"))
# 数据库客户端
else:
    DB = SqlClient(dialect='mysql', host=os.environ['DB_HOST'], port=os.environ['DB_PORT'], user=os.environ['DB_USER'], password=os.environ['DB_PASSWORD'], database=os.environ['DB_NAME'])

# 浏览器UA代理
USER_AGENTS = [
    'User-Agent:Mozilla/5.0 (Macintosh; U; Intel Mac OS X 10_6_8; en-us) AppleWebKit/534.50 (KHTML, like Gecko) Version/5.1 Safari/534.50',
    'User-Agent:Mozilla/5.0 (Windows; U; Windows NT 6.1; en-us) AppleWebKit/534.50 (KHTML, like Gecko) Version/5.1 Safari/534.50',
    'User-Agent:Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 6.0; Trident/4.0)',
    'User-Agent:Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 6.0)',
    'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.6; rv:2.0.1) Gecko/20100101 Firefox/4.0.1',
    'User-Agent:Opera/9.80 (Macintosh; Intel Mac OS X 10.6.8; U; en) Presto/2.8.131 Version/11.11',
    'User-Agent:Opera/9.80 (Windows NT 6.1; U; en) Presto/2.8.131 Version/11.11',
    'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_7_0) AppleWebKit/535.11 (KHTML, like Gecko) Chrome/17.0.963.56 Safari/535.11',
    'User-Agent: Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; Trident/4.0; SE 2.X MetaSr 1.0; SE 2.X MetaSr 1.0; .NET CLR 2.0.50727; SE 2.X MetaSr 1.0)',
    'User-Agent: Mozilla/4.0 (compatible; MSIE 7.0; Windows NT 5.1; 360SE)'
]


# ----- 任务调度函数 -----

def get_task():
    """
    从任务表读取待处理爬虫任务，如果为空则代表无可执行任务。
    :return:
    """
    # 新任务：retrys=0，即未经尝试的任务
    new_task_query = "select * from task where retrys=0  limit 1"
    # 重试任务：选择0<retrys<=5且重试时间到了的
    retry_task_query = "select * from task where retrys > 0 and retrys <= 5 and retry_time <=:t  limit 1"
    # 获取新任务或者重试任务
    data = DB.query(new_task_query).first(as_dict=True) or DB.query(retry_task_query, {'t': int(time.time())}).first(as_dict=True)
    return data


# ----- 网络请求 ----

def get_headers():
    headers = {
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        'Cache-Control': 'max-age=0',
        'Connection': 'keep-alive',
        'Cookie': '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAcwUEcAWw8FRhwbHg8ZYlRGUEFQVA8aVR0MDWZWFgINC1UKGXkaXQZnHxNaQVpTSxxLElwGbAYUYl9oUmofQRpYAWELE1tVaFdbFk8=; TrackID=1FiGEtwNetct4FGgNQnpNlMKp6j74dGrt-CL32qKHHw4tLqp2dC_zcrzM0EJrRvpB23Aut74IvBqnRQ7AhLAPAg-wlao9CxMgutE7vvHK6WE; pinId=yB-0fJX_2LWMtap2hBZ0bg; pin=婷颖瑶又; unick=婷颖瑶又; ceshi3.com=000; _tp=rjvz4zRKqH7iq1JPAD/jkiDhODEaLZHhdqy9HDGgqPvW+Ssy6uQCrDzvJP39h1no; _pst=婷颖瑶又; __jda=122270672.16306851946081006949789.1630685195.1633011476.1633014387.10; __jdc=122270672; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; token=9636abb3dacc584ac8972b1b278c9004,3,907230; __tk=afea6d4a7859ecd80c8ea64b1702c6a5,3,907230; RT="z=1&dm=jd.com&si=0cd83n808dkm&ss=ku735xmg&sl=0&tt=0&nu=129818a58de2f2670046f8f00736fda6&cl=x4b"; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM; thor=D4B8C205EB957BF5DC941492505F7AFF45AADD9F6D1C955C198D1484DBDAD8A1BD70CFA0298B7064BCE5B4B522F785FE9B81E37BF7428CD8A9BB073A68B8AE7DA0926C5FC7CA87877CA6E1ED2B489BFC94C3C3EE1BCB4C05615445029BB33C26F5223FD57CA6B398AB4569CBE7F126FEB8B159039550F67A875CE6D1071A5C2F; shshshsID=554b1eb86ce7c8a4049642fa0ed359e0_18_1633015763505; __jdb=122270672.35.16306851946081006949789|10.1633014387',
        'Host': 'list.jd.com',
        'Pragma': 'no-cache',
        'Referer': 'https://search.jd.com/Search?keyword=%E6%97%A0%E7%BA%BF%E8%80%B3%E6%9C%BA&wq=%E6%97%A0%E7%BA%BF%E8%80%B3%E6%9C%BA&page=7&s=151&click=0',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': random.choice(USER_AGENTS),
        'X-Requested-With': 'XMLHttpRequest',
        'Reference': 'www.jd.com'
    }
    return headers


def request_product(url):
    # 请求网页
    response = requests.get(url, headers=get_headers(), timeout=10)
    # 抛出异常
    response.raise_for_status()
    # 返回网页
    return response.text


# ----- 解析 -----

def parse_html(html, kind):
    product_data = []
    for item in etree.HTML(html).xpath("//li[@class='gl-item']"):
        product_item = {
            "title": " ".join([item.strip() for item in item.xpath(".//*[@class='p-name p-name-type-3']//em//text()")]),
            "price": "".join([item.strip() for item in item.xpath(".//div[@class = 'p-price']//i//text()")]).strip(),
            'sku': item.xpath("./@data-sku")[0],
            'kind': kind
        }
        if 'price' in product_item:
            product_item['price'] = float(product_item['price'])
        product_data.append(product_item)
    return product_data


# ----- 存储 -----

def save_to_sql_db(data):
    for m in data:
        DB.save_data(m,'goods_task', keys=['title','price','sku','kind'])


# ----- 主函数 -----

def main(event, context):
    task = get_task()
    print(task)
    if not task:
        return
    try:
        html = request_product(task['url'])
        data = parse_html(html, task['classment'])
        save_to_sql_db(data)
        DB.query('update task set retrys = -1 where url =:url', {'url': task['url'] })
    except requests.exceptions.HTTPError:
        retrys = task['retrys'] + 1
        t = int(time.time()) + 300 + random.randint(1, 60)
        DB.query("update task set retrys =:times,retry_time =:t where url =:url and page =:page",
                 {'times': retrys, 't': t, 'url': task['url'], 'page': task['page']})
        time.sleep(2)


if __name__ == '__main__':
    event = {
    }
    context = {}
    main(event, context)