## details 函数计算

 details分为两个部分的函数和功能，在这分别进行说明。

---

+ details部分的内容主要由以下函数构成：

    - `get_task` 函数：从数据库中获取`goods_task`表中的信息用于爬取，返回值为数据列表

   - `request_product_details`函数：用sku获得url，生成网页response，返回解码后的response

    - `parse_html`函数：入参为获得的response，找到店铺名称，店家地址，介绍，商品规格包装，可选择产品

    - `save_to_sql_db`函数：入参为经过处理的数据，将数据录入`goods`表。

而另一部分负责爬取评论相关的概述和标签

+ 由以下函数构成
	 - `request_comments`函数：通过之前的获得的sku生成评论的链接，返回response
     - `parse_comments_tags`函数：传入刚才的response值，获取其中的标签和数量并返回
     - `save_tages`函数：入参为上个函数生成的数据，将数据传入`comments_tag`中。
     - `commnet_summary`函数：传入response，或取其中评论数，照片数，视频数，追评数，好评差评中评数，最大评论页数，合并数据返回
     - `save_summary`函数：存储数据进`goods`表中，评论页数存入`comments_task`表中
     
![details逻辑关系](details.png)
