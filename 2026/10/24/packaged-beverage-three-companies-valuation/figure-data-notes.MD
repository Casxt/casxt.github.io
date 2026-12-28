# 包装水三家公司图表和数据说明

本文行情与估值日为 2026-11-27。年度实绩止于 FY2025，最新报告期为 2026H1。2026E 指已披露上半年加预测下半年。港元与人民币以 0.85580 人民币元／港元换算。预测情景不代表公司指引。

| 文件 | 用法 |
| --- | --- |
| figure-data.csv | figure 是图名代码，series 是公司或水种，period 是资料窗口，phase 是实绩、情景或图例分组，value 是图中数值 |
| capital-return-history.csv | ROE 和 ROIC 分子、期初和期末账面分母以人民币百万元列，ratio 为比率小数，basis 标示实际或滚动 12 个月 |
| operating-forecasts.csv | 三档经营情景的全年收入、归母利润、经营现金流、现金资本开支，单位人民币百万元。股本单位百万股，EPS 为人民币元 |
| water-category-history.csv | 全国研究估计、不同零售样本和数据缺口按来源分列。不同 series_id 不能连成一条连续序列 |
| water-category-scenarios.csv | 2026 指数起点为 100，2027–31 年的分水种名义零售额增长假设。合计使用基期权重乘各分类累计指数 |
| water-company-sales.csv | 厂家收入。康师傅包装水来自业绩演示，农夫、华润为财报的品类外销 |
| water-market-share.csv | 市场份额、排名或增速按 measure、market 和 entity_level 分开读取。散点图读数为约数 |
| water-market-sources.csv | 市场和品类数据的公开链接、表页或图位 |
| fusion-valuation.csv | 原始 PE、PB、PR、DCF、权重和敏感性。价格均为每股港元。公司 cr、nf、ks 对应华润、农夫、康师傅 |
| fusion-holding-returns.csv | 三经营档、四派息档和两税基的现金流结果，含 11%、15%、20% 买价、XIRR、退出后有权收款 |
| valuation-cash-schedule.csv | 条件股息逐笔税前港元、除净、到账及账面扣减，税后以现金金额乘对应税率系数 |
| historical-market-multiples.csv | 估值日和有限年报后观测，收盘、汇率和归母利润分母分列 |

figure-data 中 roe、roic_asset_proxy、roic_financing_proxy、company_water_yoy、water_sizes、industry_growth、industry_cagr、retail_share 的 value 均为百分数。profit 为人民币亿元。entry_price_index 的 100 对应估值日收盘价。

资本回报历史行按当期利润除以期初期末资本的算术平均。缺少分子、期初期末之一或任一端资本非正时留空。2026TTM 的流量等于 FY2025 加 2026H1 减 2025H1，资本采用 2025H1 和 2026H1 两端。资产侧采用平均厂房设备及严格贸易净营运资本。融资侧用归母权益、少数权益、非租赁有息债及匹配的已宣未付股息，广扣披露现金存款、已识别非经营财资资产和投资。经营现金无法完全拆分，融资侧结果可能偏高。roe_retained 为无已核未来股息时的归母留存情景预测。未来缺少匹配的融资侧分母，图中只画历史。

派息结果在股东取得分派权时调整权益，实际现金按假设收款日期。延后一年仍有权的股息可以在退出后首次到账。折现按实际天数除以 365。示例税率仅扣股息。

## 原始财报

- 华润饮料 [招股书](https://www1.hkexnews.hk/listedco/listconews/sehk/2024/1015/2024101500010_c.pdf)、[2025 年报](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0424/2026042401491_c.pdf)、[2026 年中报](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0924/2026092400869_c.pdf)。
- 农夫山泉 [2022 年报](https://www1.hkexnews.hk/listedco/listconews/sehk/2023/0414/2023041400852.pdf)、[2024 年报](https://www1.hkexnews.hk/listedco/listconews/sehk/2025/0425/2025042503151.pdf)、[2025 年报](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0417/2026041701390_c.pdf)、[2026 年中报](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0924/2026092401878_c.pdf)。
- 康师傅 [2025 年报](https://www.hkexnews.hk/listedco/listconews/sehk/2026/0427/2026042700361.pdf)、[2026 年中报](https://www1.hkexnews.hk/listedco/listconews/sehk/2026/0825/2026082500422.pdf)。
- 换汇采用估值日 [外汇管理局中间价](https://www.safe.gov.cn/AppStructured/hlw/RMBQuery.do?endDate=2026-11-27&queryYN=true&startDate=2026-11-27)。

## 重绘

下载 figure-data.csv 和 redraw.py 到同一目录，使用已安装 Matplotlib、Pillow 及可用中文字体的 Python 运行。

    python3 redraw.py --font /path/to/your-cjk-font.ttc

默认在同一目录写入 WebP，也可传 --output 指定一个已创建的目录。程序读取公开底表，离线运行。
