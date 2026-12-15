# 基于Flask的京东电商手机销售数据分析系统设计与实现

**项目编号** `A-027`  
**技术栈** Flask

需要源码、SQL 或配套资料，请通过[领取说明](https://github.com/shiyecoder/project-showcase/blob/main/GET-PROJECT.md)里的微信或抖音联系，发送「领取项目 A-027，基于Flask的京东电商手机销售数据分析系统设计与实现」。具体材料以回复为准。

## 项目简介

本系统是一个基于 Web 的交互式数据可视化分析平台，利用 Flask 框架搭建后端服务，集成 ECharts 实现前端动态图表展示，完成对京东手机销售数据的采集、清洗、存储、分析及可视化全流程。面向中小电商企业、营销人员或研究者，提供轻量级、易扩展的数据分析工具，辅助销售决策与市场研究。

**品牌竞争分析**　对比各手机品牌的销量、市场份额和竞争态势。

**价格区间细分**　按低端/中端/高端划分，分析各价位段的销售表现。

**综合数据洞察**　多维度交叉筛选分析，发现数据背后的业务规律。

#### 核心功能

**FR-1.1 数据集说明**

- **品牌覆盖**　华为、苹果、小米、OPPO、vivo、荣耀、三星、一加、真我共 9 个品牌。
- **型号数量**　涵盖各品牌主流型号共 48 款机型，型号与参考价格贴近真实市场。
- **时间范围**　2024年1月1日 2024年12月31日，覆盖全年12个月。
- **季节特征**　618（6月）、双11（11月）、双12（12月）等促销月份销量更高。
- **销量规律**　高端机型销量较低（5300），中低端机型销量较高（202000）。
- **优惠力度按价位分档**　低端 30100元、中端 50300元、高端 100800元。

- **销售额字段**　已在数据集中预计算（price × sales_volume）。

**FR-2.2 数据入库**

编写数据入库脚本，读取 jd_phone_sales.csv 并将清洗后数据批量导入 MySQL。为常用查询字段建立索引，优化查询效率。

**FR-2.3 高效查询**

支持高效的结构化数据查询与数据管理。采用数据分页查询减少数据传输量。优化 SQL 查询语句，保证大数据量下的响应速度。

**FR-3.1 RESTful API 设计**

基于 Flask 框架开发标准化 RESTful API 接口。编写数据格式校验脚本，确保前后端数据一致性。

**FR-3.2 核心数据接口**

- **品牌销量查询接口**　按品牌维度统计销量排名。
- **价格分布统计接口**　统计不同价格区间的产品分布情况。
- **月度销售趋势接口**　按月度/时间维度展示销售变化趋势。
- 支持按品牌、价格、时间等维度进行动态筛选查询。

支持多维度数据查询与分析服务。

- **图表支持动态筛选**　用户可按品牌、价格区间、时间段等条件筛选数据。

模拟生成的京东手机销售数据集 jd_phone_sales.csv（6000条，由 generate_data.py 脚本生成）。

#### 业务流程与规则

**约束条件**

- **数据来源**　使用 generate_data.py 脚本模拟生成的仿真数据集（jd_phone_sales.csv），品牌、型号、价格贴近真实市场。
- **部署环境**　优先支持本地部署，可扩展至云服务器。
- **浏览器支持**　优先适配 Chrome 和 Edge。

#### 系统设计

- **数据来源**　模拟生成数据集（jd_phone_sales.csv，6000条）。

请求自上而下穿过各层，返回值再自下而上封装。登录态校验通过装饰器注入到每个接口函数上。

本系统前端为静态页面，未使用前端框架，页面之间通过超链接跳转，数据由后端模板或接口直接渲染。

## 界面截图

[![项目界面 1](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/01.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/01.jpg)
[![项目界面 2](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/02.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/02.jpg)

[![项目界面 3](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/03.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/03.jpg)
[![项目界面 4](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/04.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/04.jpg)

[![项目界面 5](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/05.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/05.jpg)
[![项目界面 6](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/06.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/06.jpg)

[![项目界面 7](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/07.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/07.jpg)
[![项目界面 8](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/08.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/08.jpg)

[![项目界面 9](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/09.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/09.jpg)
[![项目界面 10](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/10.jpg)](https://raw.githubusercontent.com/shiyecoder/project-showcase/dd8564be01bfc10046bf0d60d350e22dd5e28686/assets/project-details/a-027/10.jpg)

[返回项目总目录](https://github.com/shiyecoder/project-showcase)
