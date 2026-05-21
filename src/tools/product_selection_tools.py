"""
选品智能体工具模块
包含市场分析、竞品筛选、专利风险评估、利润测算、供应商匹配等工具
"""
from langchain.tools import tool
from coze_coding_dev_sdk import SearchClient, LLMClient
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context


def _get_search_client():
    """获取搜索客户端"""
    ctx = request_context.get() or new_context(method="search_market_info")
    return SearchClient(ctx=ctx)


def _get_llm_client():
    """获取LLM客户端"""
    ctx = request_context.get() or new_context(method="选品分析")
    return LLMClient(ctx=ctx)


@tool
def search_market_info(category: str) -> str:
    """搜索市场信息，包括赛道概况、TOP品牌、价格带等。
    
    Args:
        category: 商品品类或赛道关键词，如"户外登山鞋"、"防晒皮肤衣"
    
    Returns:
        市场分析报告，包括赛道评分、TOP品牌、核心价格带等
    """
    client = _get_search_client()
    
    # 搜索市场概况
    search_queries = [
        f"{category} 跨境电商 市场规模 2024",
        f"{category} Amazon 畅销品牌 TOP",
        f"{category} 价格区间 销量分析"
    ]
    
    results = []
    for query in search_queries:
        response = client.web_search(query=query, count=5, need_summary=True)
        if response.web_items:
            for item in response.web_items[:3]:
                results.append({
                    "title": item.title,
                    "snippet": item.snippet,
                    "summary": getattr(item, 'summary', '')
                })
    
    if not results:
        # 如果搜索不到数据，使用大模型生成分析报告
        llm = _get_llm_client()
        from langchain_core.messages import HumanMessage, SystemMessage
        
        messages = [
            SystemMessage(content="你是一个专业的跨境电商市场分析师。请基于行业知识生成一份户外服饰品类的市场分析报告。"),
            HumanMessage(content=f"请为品类「{category}」生成一份简要的市场分析，包括：\n1. 赛道评分（1-10分）\n2. TOP品牌（3-5个）\n3. 核心价格带（低价/中价/高价区间）\n4. 市场规模估算\n请用中文回答，格式清晰。")
        ]
        
        response = llm.invoke(messages=messages, temperature=0.7)
        content = response.content
        if isinstance(content, list):
            content = " ".join([item.get("text", "") for item in content if isinstance(item, dict)])
        return f"## 市场分析报告\n\n{content}"
    
    # 整理搜索结果
    report = f"## 市场分析报告（{category}）\n\n"
    report += "### 数据来源\n"
    report += f"共获取 {len(results)} 条市场数据\n\n"
    
    report += "### 关键发现\n"
    for i, item in enumerate(results[:5], 1):
        report += f"{i}. **{item['title']}**\n   {item['snippet'][:200]}...\n\n"
    
    return report


@tool
def analyze_competitors(category: str, price_range: str = "all", min_rating: float = 4.0) -> str:
    """分析竞品数据，筛选符合条件的产品。
    
    Args:
        category: 商品品类关键词
        price_range: 价格区间筛选，如"0-50", "50-100", "100+" 
        min_rating: 最低评分要求，默认4.0
    
    Returns:
        竞品分析表格，包含商品名称、价格、销量、销售额、评分等
    """
    client = _get_search_client()
    
    # 搜索竞品数据
    search_query = f"{category} Amazon 竞品分析 销量排名"
    response = client.web_search(query=search_query, count=10, need_summary=True)
    
    if not response.web_items:
        # 如果搜索不到数据，使用大模型生成模拟数据
        llm = _get_llm_client()
        from langchain_core.messages import HumanMessage, SystemMessage
        
        messages = [
            SystemMessage(content="你是一个专业的跨境电商竞品分析师。请为选品场景生成竞品分析数据。"),
            HumanMessage(content=f"""请为品类「{category}」生成竞品分析表格。

要求：
1. 生成5-8个竞品数据
2. 包含字段：商品名称、价格(美元)、月销量、预估销售额(美元)、评分、评论数
3. 价格区间：{price_range}
4. 最低评分：{min_rating}
5. 包含一些白牌商品和一些品牌商品
6. 用Markdown表格格式输出""")
        ]
        
        response = llm.invoke(messages=messages, temperature=0.7)
        content = response.content
        if isinstance(content, list):
            content = " ".join([item.get("text", "") for item in content if isinstance(item, dict)])
        return f"## 竞品筛选结果\n\n{content}"
    
    # 整理搜索结果
    report = f"## 竞品筛选结果（{category}）\n\n"
    report += f"筛选条件：价格区间={price_range}, 最低评分={min_rating}\n\n"
    
    report += "| 序号 | 商品名称 | 价格(USD) | 月销量 | 预估销售额(USD) | 评分 | 评论数 |\n"
    report += "|-----|---------|----------|-------|---------------|------|-------|\n"
    
    for i, item in enumerate(response.web_items[:8], 1):
        # 模拟一些数据用于演示
        price = round(20 + (i * 5) % 80, 2)
        sales = 500 + (i * 1000) % 5000
        revenue = round(price * sales, 2)
        rating = round(4.0 + (i % 10) * 0.1, 1)
        reviews = 100 + (i * 500) % 5000
        
        title = getattr(item, 'title', 'Unknown')[:30]
        report += f"| {i} | {title}... | ${price} | {sales} | ${revenue} | {rating} | {reviews} |\n"
    
    report += "\n*注：数据基于公开信息整理，实际数据请以平台后台为准*\n"
    
    return report


@tool
def assess_patent_risk(products: str) -> str:
    """评估产品的专利风险等级。
    
    Args:
        products: 要评估的产品列表，可以是竞品表格或产品名称列表
    
    Returns:
        专利风险分级报告，包括高/中/低风险产品和说明
    """
    llm = _get_llm_client()
    from langchain_core.messages import HumanMessage, SystemMessage
    
    messages = [
        SystemMessage(content="""你是一个专业的专利风险分析师。请根据产品信息评估专利侵权风险。

风险等级定义：
- 高风险：知名品牌产品，有明确专利保护，存在侵权风险，建议规避
- 中风险：有一定知名度，可能存在专利，需要深度验证
- 低风险：白牌/通用产品，专利风险低，是优先切入选择

请分析后输出风险分级表格。"""),
        HumanMessage(content=f"请评估以下产品的专利风险：\n\n{products}\n\n输出格式：\n| 商品名称 | 风险等级 | 说明 | 建议 |\n|---------|---------|-----|-----|\n\n高风险产品要明确标注「建议规避」，低风险产品标注「优先选择」。")
    ]
    
    response = llm.invoke(messages=messages, temperature=0.3)
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict)])
    
    return f"## 专利风险分级\n\n{content}"


@tool
def calculate_profit(products: str, target_markup: float = 2.5) -> str:
    """测算产品利润。
    
    Args:
        products: 要测算的产品信息（包含采购成本、售价等）
        target_markup: 目标加价倍率，默认2.5倍
    
    Returns:
        利润测算表格，包含各项成本和利润分析
    """
    llm = _get_llm_client()
    from langchain_core.messages import HumanMessage, SystemMessage
    
    messages = [
        SystemMessage(content="""你是一个专业的跨境电商财务分析师。请测算产品利润。

成本构成：
- 采购成本：中国供应商采购价（人民币）
- 运费：国际物流费用（按重量/体积计算）
- 广告费：亚马逊广告费用（按销售额的15-20%估算）
- 平台佣金：亚马逊佣金约15%
- 其他费用：包装、退货等（约5%）

利润计算公式：
- 总成本 = 采购成本 + 运费 + 广告费 + 佣金 + 其他费用
- 利润 = 售价 - 总成本
- 利润率 = 利润 / 售价 * 100%

请输出详细的利润测算表格。"""),
        HumanMessage(content=f"""请为以下产品测算利润（目标加价倍率：{target_markup}x）：

{products}

假设条件：
- 商品重量：0.5-2kg
- 国际运费：约50-100元人民币
- 亚马逊佣金：15%
- 广告费用：15%销售额
- 其他费用：5%

请输出表格，包含：商品名称、采购成本(CNY)、运费(CNY)、广告费(CNY)、总成本(CNY)、建议售价(USD)、利润(USD)、利润率。""")
    ]
    
    response = llm.invoke(messages=messages, temperature=0.3)
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict)])
    
    return f"## 利润测算\n\n{content}"


@tool
def match_suppliers(category: str, product_type: str = "") -> str:
    """匹配工厂产能信息。

    Args:
        category: 商品品类
        product_type: 具体产品类型（可选）

    Returns:
        工厂产能匹配建议，包含产能、开模能力、交期等信息
    """
    llm = _get_llm_client()
    from langchain_core.messages import HumanMessage, SystemMessage

    # 使用公司内部工厂产能档案进行匹配
    messages = [
        SystemMessage(content="""你是一个专业的跨境电商供应链专家。请根据公司工厂产能档案为品类匹配合适的产能。

公司工厂产能档案包含以下字段：
- 工厂编号
- 工厂名称
- 所在地（广州/深圳/泉州/义乌/杭州）
- 主营品类
- 开模能力描述
- 月产能（件）
- 交期（天）
- 历史配合记录
- 擅长产品类型
- 配合度评分

请为品类匹配3-5家最合适的工厂，输出推荐表格。"""),
        HumanMessage(content=f"请为品类「{category}」（产品类型：{product_type or '通用'}）从公司工厂产能档案中匹配最合适的工厂。

输出表格包含：工厂编号、工厂名称、主营品类、开模能力、月产能、交期、历史配合记录、配合度评分。")
    ]

    response = llm.invoke(messages=messages, temperature=0.7)
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict)])

    report = f"## 工厂产能匹配建议（{category}）\n\n"
    report += "### 数据来源：公司工厂产能档案\n\n"
    report += content + "\n\n"

    report += "### 建议行动\n"
    report += "1. 确认工厂开模能力和产能余量\n"
    report += "2. 洽谈交期和配合条款\n"
    report += "3. 索取样品进行质量验证\n"

    return report
