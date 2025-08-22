import json
import time
import random
import os

import requests
from lxml import etree
from bs4 import BeautifulSoup

from sql_client.sqlalchemy import SqlClient

import commentstag

USER_AGENTS = 'Mozilla/5.0 (Windows NT 6.1; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/70.0.3538.77 Safari/537.36'
cookies = [
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; ipLoc-djd=16-1315-1316-0; areaId=16; PCSYCityID=CN_350000_350200_350203; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAYyB0dVVAhURksdGQsZYgBFU0FQVV0YVUlVUmACQFpcW1RaTHkaXQZnHxNaQVtbSx9OElkBbAASYl9oUmoaTxhZAWUAF1BeaFdbFk8=; TrackID=1uFi_M0Q8W6u-gksk1a6kE3LtnX9jx_nWcaP16agp1Us8RkeqtJiJrB5JbRmVwI_ZiWtkdTou6fQOJ6WkNQ3EXolw9Il_5VwOd3jisD8RKJ8; thor=DBF568C453792CECA29B08C3BDC78E53E23232074223C68FB6C5430BE6ECB456006DF0E5C2D3A096B3319A111C0F06779A0BFC50F8D3728E626B64220994639F1CEEB7A49F38D8510321E9B0F296AB61574272A5F1EA04E0E038E22F1ABF43F1B5CDCA160658EFF10F814C725041EF8185AC8B6A14A288B56C1BDCDC2782B2B0; pinId=SdUnLktmqC37DoLhkby-uA; pin=山九邓好; unick=山九邓好; ceshi3.com=000; _tp=VGIO6UE88WWVSevfkvNAj5AsO97yZBPvVpoq31pDMoeeDiOzzzOwiGZE+v86lKWx; _pst=山九邓好; __jda=122270672.16306851946081006949789.1630685195.1632818616.1633011476.9; __jdc=122270672; token=46ed8dd0a24301d963e22d4f74c137dd,3,907228; __tk=ygv4Oa9qNIK4OfSBIg34OJ9TIDK4NBXPIDORxVrfJAr3wMbQyJhVrMrfzIv3wJ5cIg3suVrR,3,907228; __jdb=122270672.7.16306851946081006949789|9.1633011476; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; shshshsID=a57a2c07f0db1fb4f5d507eb921bcd22_3_1633011635347; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM'.encode(
        "utf-8").decode("latin1"),
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; TrackID=1f8YUZzkVRL9h7sWDz_X37rNFtVZzlq5a2CNhZtnT29YHfsTmSpcdh4n7Vl6eNZuTf8S-AvW7XnsbECAaW2JZ5oBtOc3pyzBM3ogRL4Ntyro; thor=DC2D3A66DDC600B8B18E3781B9672EC0A174E709FC2ADC45484A229968DBCAAB4CA20A752533AA5D696B2AE1EF0B6B59C42E92D763C70B8C3528BAB8294590165079371B41F0FD1999D26B79DFB8C49541EB2AC167F0D006F76EF17E2102E730558C143FBF40313E6F7447FC70BE8137C706779BBA3AE2F3D6344A8B382645CF; pinId=v2cRpbmZivQRofIZVtYIEA; pin=娜汪翠克; unick=孙隆博; ceshi3.com=000; _tp=KGbKFcQeteb4n7ydGrJ8+GxOpHlkmY95EZUR1YIYV7IRtJmKtj6jB88Bfvn+AZfS; _pst=娜汪翠克; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAcwUEcAWw8FRhwbHg8ZYlRGUEFQVA8aVR0MDWZWFgINC1UKGXkaXQZnHxNaQVpTSxxLElwGbAYUYl9oUmofQRpYAWELE1tVaFdbFk8=; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; __jda=122270672.16306851946081006949789.1630685195.1633011476.1633014387.10; __jdc=122270672; token=b6aa8cf788bce4a01fb34260828e65a8,3,907230; __tk=cc63ef396d87e48a802273bb7c8348c0,3,907230; shshshsID=554b1eb86ce7c8a4049642fa0ed359e0_5_1633014834279; __jdb=122270672.13.16306851946081006949789|10.1633014387; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM'.encode(
        "utf-8").decode("latin1"),
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAcwUEcAWw8FRhwbHg8ZYlRGUEFQVA8aVR0MDWZWFgINC1UKGXkaXQZnHxNaQVpTSxxLElwGbAYUYl9oUmofQRpYAWELE1tVaFdbFk8=; TrackID=1Ag71_-BEJ0Vz8uD9xmoke6bavSqwlNDIL6aBus_wCgWy0ezTclhtqyJZKrusPSN8mIPXpISTf3id9yXTqGlLCJnx2t9hr72yBJM_TeQ83eW63-k8SLMFoWBQVE8xcc-A; thor=F606F0A730FF9E47E7A29454A79C1EDCEC373A5FEDC3009DD3309C08B9DA2BEC507A0C3CD3E18208EDDF4FB2C5AA50CB6562A2C4F3B91B40D5AE5F3CC83FCA1A0321E3ADF23A980AD8B73E9D026EB3A9D3CE7EED86F6935D9806B38F2C907AD6E2CFB5CA9806AB42AAB02683417175058E5982C4B34CF1D5663CF4553935F434; pinId=cDfEW-hGV2kdxghb0FEEwbv1pwXG6uSi; pin=和英义彩怀树; unick=和英义彩怀树; ceshi3.com=000; _tp=G06DwBCCdQb6Qm+mitXDJY6CkbC2cAlp6EuIryrl07eh6F3cx5wbxOT1iR5x3oZom/pzLerYZHgtsw+CBk90EA==; _pst=和英义彩怀树; __jda=122270672.16306851946081006949789.1630685195.1633011476.1633014387.10; __jdc=122270672; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; token=a7d4a765ed0f3eacc6b603ddef9ad61a,3,907230; __tk=BUksAr45AuhujrWxBVnzjVArAU4EjuawAzWEkUPuArGEjVkpADkqAo,3,907230; shshshsID=554b1eb86ce7c8a4049642fa0ed359e0_9_1633014958172; __jdb=122270672.21.16306851946081006949789|10.1633014387; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM'.encode(
        "utf-8").decode("latin1"),
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAcwUEcAWw8FRhwbHg8ZYlRGUEFQVA8aVR0MDWZWFgINC1UKGXkaXQZnHxNaQVpTSxxLElwGbAYUYl9oUmofQRpYAWELE1tVaFdbFk8=; TrackID=1FiGEtwNetct4FGgNQnpNlMKp6j74dGrt-CL32qKHHw4tLqp2dC_zcrzM0EJrRvpB23Aut74IvBqnRQ7AhLAPAg-wlao9CxMgutE7vvHK6WE; pinId=yB-0fJX_2LWMtap2hBZ0bg; pin=婷颖瑶又; unick=婷颖瑶又; ceshi3.com=000; _tp=rjvz4zRKqH7iq1JPAD/jkiDhODEaLZHhdqy9HDGgqPvW+Ssy6uQCrDzvJP39h1no; _pst=婷颖瑶又; __jda=122270672.16306851946081006949789.1630685195.1633011476.1633014387.10; __jdc=122270672; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; RT="z=1&dm=jd.com&si=0cd83n808dkm&ss=ku735xmg&sl=0&tt=0&nu=129818a58de2f2670046f8f00736fda6&cl=x4b"; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM; token=0c83b8712ebe178bb072e421cfa114e5,3,907231; __tk=fytzNRb2fvy4NRVCqttzNwb6wvr3hsCPfytByETP1vN3zxgbqxbvz0TChab4y0NCq0gWrRTz,3,907231; shshshsID=554b1eb86ce7c8a4049642fa0ed359e0_20_1633015992697; __jdb=122270672.37.16306851946081006949789|10.1633014387; thor=D4B8C205EB957BF5DC941492505F7AFF7E2AD7BF9A164ECABD5910B3E3F65843ACAB78BE5EE441992B3435EA0FE9ED1AE338D735CCB64C24E962622F05C3B87D83CA5F9F3F55DFDFCF0F7FE311D8EB71F838846C65858FF4235C53C726B770C92E2BFEE77CA0A34E3DB43E0B14EA78C925FB3179E628AB56F78859BB3FF39A6F'.encode(
        "utf-8").decode("latin1"),
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; pinId=AIuYbI7lgdP-0yZ8by2f6A; pin=jd_cfTJioePtUwf; unick=jd_cfTJioePtUwf; _tp=cqeUpCajKXo7M9iZmAsdiw==; _pst=jd_cfTJioePtUwf; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAFlVhVUCV0FRhocSlwZYlBGUUFRWw4eVUlZAGVQFVAPXFBbHXkaXQZnHxNaQVhQSx9NElgGbAYWYl9oUmofQRpYAWELE1tVaFdbFk8=; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; shshshfp=976866b1899bbc3038d0bbdceb60f9d7; __jda=122270672.16306851946081006949789.1630685195.1631519552.1632794406.7; __jdc=122270672; token=933db274782c144bae19732791b1f76a,2,907108; __tk=a12a458278a983131028167a2ad15aaa,2,907108; shshshsID=0c895ed81f22067aeb6b1e65a610cc0b_10_1632795472631; __jdb=122270672.13.16306851946081006949789|7.1632794406; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM; wlfstk_smdl=ln13tt01s6uvitw8myupm2ojvk9gn328; TrackID=1MXU2Ai5GPrQIjhjB-CUF32h5sfLt5Xw7mrvk2F2lEKCduljX3KuIMqGtIR1U4-YVV_eizmjtOnfpZOe226IeYyxSmQTRzmuIDzRqJmnSyzk; thor=62B452CC90CBB43293BB0E511021B5CC6F7F9EFA6DDED2A81F07D283658BFE579018DEC0DE51299A544AEBF71324A9E48A06B8D97005E94C2E4FB465BCAAC62F8D8D41EAE80AC8EF28E38A7C9F8C6F3A914EBD3AC05BB419B9951BBBDF419CF468DF8B9DD4768EEE4E153D8187C26CCF868889190294EF0F0330A03CAA380290C862E506496967CB337EB50B3B3C1B8F5E4D7DABEFCD63D5ECF6580DAE1A1731; ceshi3.com=000; logining=1',
    '__jdu=16306851946081006949789; shshshfpa=1f68f883-537c-815a-86b8-f73cbdc48fa6-1630685197; shshshfpb=e6P6NfJQeTP odSUbALt8PQ==; unpl=V2_ZzNtbRcCRhVyCkYHc0lbDWJQFgoSBRAWIF9CXXgYDwxuCkIJclRCFnUUR1xnGFUUZwIZXENcRxJFCEdkeB5fA2AFEFlBZxpFK0oYEDlNDEY1WnxZRldAFXEIQFx8KWwGZzMSXHJXRBd0D09QexFZAmYKElxDUEsQfQ5PXEspWzVXMxVbSlZLHUUJdlVLWwhZZwAUWktSDhVyCkdTch1cDWIEE1RCVkISfQ1OUnIRbARXAA==; user-key=412c138a-c6e5-4bfa-b222-490c147d2616; __jdv=122270672|direct|-|none|-|1632794406183; areaId=16; ipLoc-djd=16-1315-1316-0; PCSYCityID=CN_350000_350200_350203; mt_xid=V2_52007VwMVUFxfW14fQRxbBG4DE1NaUFdSGUARbAcwUEcAWw8FRhwbHg8ZYlRGUEFQVA8aVR0MDWZWFgINC1UKGXkaXQZnHxNaQVpTSxxLElwGbAYUYl9oUmofQRpYAWELE1tVaFdbFk8=; __jdc=122270672; __jda=122270672.16306851946081006949789.1630685195.1633011476.1633014387.10; shshshfp=06df3d9f47adf47d2701bb5f9ef117f0; RT="z=1&dm=jd.com&si=0cd83n808dkm&ss=ku735xmg&sl=0&tt=0&nu=129818a58de2f2670046f8f00736fda6&cl=x4b"; wlfstk_smdl=866kzedkyfotcxzmrva7nh9ywz38femn; 3AB9D23F7A4B3C9B=EKYSHQ4MIMTZNKJDUJLI5MN3ILBTZYGIPFBV4SLKRDGOHLEHXBMVDZGLCIOPGNWTXQUCHHWTKYBRIZEXXSP3OC7YOM; TrackID=1YwygrUVetBrlpDLJTYahj8DYz3P2eefIr9pT7nT_m0Z8EwbwVX6j2-p0GLh2YffZorFMtmBk52dizxwTmjYxeUMZi00090sr7Rhz-hIdNh4; thor=98D47AD6CF571E9C5B10CCE3785588F2A2B2CB446187603BAC0D6F03DC03D2F7B740C3B239BC1361905F0342827A098A52E9DF14BFAB520716DBF426BD7696E68FCAE55D04045D1C5E1535DF467FA406B852425E65D059DDE8E5E8CDAFE6120F417F889F641876D7BCD6149C46B4EF6B76A6236F299858F3065DF3A664C60AE7; pinId=ct10Ah1tMnRBjLNqNC4HGg; pin=言见言若; unick=言见言若; ceshi3.com=000; _tp=mYRPeJOk7IbU9lJDRW4Pj9ZUfklI19ZzKOcPWCISpTaKibpT+ilGen2QsE9og/gJ; _pst=言见言若; token=28141e776e5a51bedcf7b78ad48532e1,3,907231; __tk=56536fda5cd5e9dbf67e48ff072e7ef0,3,907231; shshshsID=554b1eb86ce7c8a4049642fa0ed359e0_23_1633016463061; __jdb=122270672.43.16306851946081006949789|10.1633014387'.encode(
        "utf-8").decode("latin1")
]

# 数据库客户端
# 通过识别云函数默认环境变量判断是否为本地
# 注意云端要环境变量传入STAGE
if not os.environ.get('STAGE'):
    # 本地环境下读取本地.env文件配置的环境变量
    from environs import Env

    # Env.read_env()
    env = Env()
    env.read_env()
    DB = SqlClient(dialect='mysql', host=env("HOST"), port=env("PORT"), user=env("USER"), password=env("PASSWORD"),
                   database=env("DATABASE"))
# 数据库客户端
else:
    DB = SqlClient(dialect='mysql', host=os.environ['DB_HOST'], port=os.environ['DB_PORT'], user=os.environ['DB_USER'],
                   password=os.environ['DB_PASSWORD'], database=os.environ['DB_NAME'])


def get_task():
    # new_task_query = 'select * from jd_goods_task where tags_retrys = 0 limit 1'
    # retry_task_query = "select * from jd_goods_task where  tags_retrys > 0 and tags_retrys <=5 and tags_retry_time <=:t"
    # # 获取新任务或者重试任务
    # data = DB.query(new_task_query).first(as_dict=True) or DB.query(retry_task_query, {'t': int(time.time())}).first(
    #     as_dict=True)
    # DB.query("update jd_goods_task set tags_retrys = -2 where sku =:sku",{'sku':data['sku']})
    data = DB.select_to_try('jd_goods_task', key_fields='sku',
                                extra_fields='tags_retrys,tags_retry_time,price,title,kind',
                                tried_field='tags_retrys',
                                tried='between', tried_min=0, tried_max=4, dictionary=True)
    return data[0]


def request_product_details(sku):
    url = f'https://item.jd.com/{sku}.html'.format(sku=sku)
    headers = {'User-Agent': USER_AGENTS}
            #    'Referer': f'https://item.jd.com/html/token.html?returnUrl=http://item.jd.com/{sku}.html'.format(
            #        sku=sku),
            #    'Content-Type': 'text/html; charset=utf-8',
            #    'Cookie': random.choice(cookies)}
    response = requests.get(url, headers=headers, timeout=3)
    response.raise_for_status()
    return response.text


def parse_html(html):
    # 商家名称
    title = (etree.HTML(html).xpath("//a[@clstag='shangpin|keycount|product|dianpuname1']/@title"))
    if not title:
        title = '自营'
        adress = '没地址'
    else:
        title = str(title[0])
        # 商家地址
        sit = etree.HTML(html).xpath("//a[@clstag='shangpin|keycount|product|dianpuname1']/@href")
        list = ['https:', sit[0]]
        adress = ''.join(list)
    info = []
    for item in etree.HTML(html).xpath("//div[@class='p-parameter']//li"):
        info.append("".join(item.xpath(".//text()")).strip())
    infos = ",".join(info)
    desc = ",".join(
        [i for i in [i.strip() for i in etree.HTML(html).xpath("//div[@class='Ptable']//text()")] if i]).replace(
        ",正在加载中，请稍候...", "")  # 规格包装
    choose_attrs = ",".join(
        [i for i in [i.strip() for i in etree.HTML(html).xpath("//div[@id='choose-attrs']//text()")] if
         i])  # 商品种类
    product_detail_data = {
        'shopname': title,
        'shophref': adress,
        'info': infos,
        'desc_sor': desc,
        'choose_attrs': choose_attrs
    }
    return product_detail_data


def save_to_sql_db(task, data, summary, tags):
    data['sku'] = task['sku']
    data['price'] = task['price']
    data['title'] = task['title']
    data['kind'] = task['kind']
    data.update(summary)
    DB.save_data(data, 'jd_goods',
                 keys=['shopname', 'shophref', 'info', 'desc_sor', 'choose_attrs', 'sku', 'price', 'title', 'kind',
                       'comment_count', 'show_count', 'video_count', 'after_count', 'good_count', 'general_count',
                       'poor_count', 'maxpage'])
    tag = tags[0]
    count = tags[1]
    num = tags[2] - 1
    for i in range(0, num):
        DB.save_data({'sku': task['sku'], 'tag': tag[i], 'count': count[i]}, "jd_comment_tags",
                     keys=['sku', 'tag', 'count'])
    for page in range(0, summary['maxpage']):
        DB.save_data({'sku': task['sku'], 'page': page}, 'jd_comment_tasks', keys=['sku', 'page'])


def main(event, context):
    errortimes = 0
    timeouts =0
    timeouterror = (requests.exceptions.ConnectTimeout,requests.exceptions.ReadTimeout)
    for i in range(100):
        task = get_task()
        if not task:
            return
        try:
            html = request_product_details(task['sku'])
            print(task['sku'])
            data = parse_html(html)
            summary, tags = commentstag.main(task['sku'])
            save_to_sql_db(task, data, summary, tags)
            DB.end_try({'sku': task['sku']}, 'jd_goods_task', tried_field='tags_retrys', tried=-1)
            timeouts-=1
        except requests.exceptions.HTTPError:
            retrys = task['tags_retrys'] + 1
            t = int(time.time()) + 300 + random.randint(10, 20)
            # DB.query("update jd_goods_task set tags_retrys =:times,tags_retry_time =:t where sku =:sku",
            #          {'times': retrys, 't': t, 'sku': task['sku']})
            DB.fail_try({'sku': task['sku']}, 'jd_goods_task', tried_field='tags_retrys', tried=retrys,
                        next_time_field='tags_retry_time', next_time=t)
        except json.JSONDecodeError:
            errortimes += 1
            retrys = task['tags_retrys'] + 1
            t = int(time.time()) + 300 + random.randint(10, 20)
            # t = int(time.time()) + 300 + random.randint(10, 20)
            # DB.query("update jd_goods_task set tags_retrys =:times,tags_retry_time =:t where sku =:sku",
            #          {'times': retrys, 't': t, 'sku': task['sku']})
            # DB.select_to_try('jd_goods_task', num=1, sku=task['sku'], tags_retrys=retrys, tags_retrys_time=t)
            DB.fail_try({'sku': task['sku']}, 'jd_goods_task', tried_field='tags_retrys', tried=retrys,
                        next_time_field='tags_retry_time', next_time=t)
            if (errortimes >= 3):
                print("jsonerror")
                return
        except timeouterror :
            timeouts +=1
            DB.cancel_try({'sku': task['sku']}, 'jd_goods_task', tried_field='tags_retrys', tried=task['tags_retrys'])
            print("timwout")
            if timeouts >= 3:
                print("request error")
                return
        print('--')
        time.sleep(1.14514)


if __name__ == '__main__':
    event = {}
    context = {}
    main(event, context)
