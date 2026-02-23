# -*- coding: utf-8 -*-
"""
小红书爆款文案模板引擎
5 套模板 x 5 个标题 = 25 种组合
"""

import random


def _fmt(template, product):
    """将模板中的占位符替换为产品信息"""
    price = product.get("price", 0)
    # 整数价格不显示小数点
    if isinstance(price, float) and price == int(price):
        price = int(price)
    return template.format(
        name=product.get("name", ""),
        brand=product.get("brand", ""),
        price=price,
        features=product.get("features", ""),
        target_audience=product.get("target_audience", ""),
        use_scenario=product.get("use_scenario", ""),
        category=product.get("category", ""),
    )


# ---- 模板定义 ----

TEMPLATES = {
    "种草文": {
        "description": "真实体验感的安利推荐，适合拉新种草",
        "titles": [
            "姐妹们！这个{name}真的绝了！用过最好的没有之一",
            "后悔没早买！{brand}{name}让我的运动体验直接升级",
            "入手{name}一个月，说说真实感受，真心推荐",
            "被朋友安利的{brand}{name}，用完我直接回购了",
            "运动党必入！这款{name}性价比也太高了吧",
        ],
        "body": """嗨～今天来给大家种草一个我最近超爱的运动好物！

就是这款【{brand} {name}】，价格才{price}元，性价比真的超高！

先说说我为什么买它：
作为{target_audience}，一直在找一款好用的{category}，试了好几款都不太满意。直到朋友推荐了这款，用了之后真的惊喜！

最打动我的几个点：
{features}

使用场景：
{use_scenario}

真实使用感受：
- 做工质感很好，拿到手就觉得值
- 用起来很顺手，新手也能快速上手
- 坚持用了一个月，效果真的看得见

适合人群：{target_audience}

总结：如果你也在找一款好用的{category}，这款真的可以闭眼入！{price}元的价格，这个品质，真的赚到了！

#运动健身 #{category} #好物推荐 #运动装备 #{name}""",
    },
    "测评文": {
        "description": "专业客观的产品测评，适合建立信任",
        "titles": [
            "{brand}{name}深度测评：用了30天，优缺点全告诉你",
            "全网最真实的{name}测评！花{price}元到底值不值？",
            "{name}开箱测评｜运动博主的专业视角",
            "买前必看！{brand}{name}测评，帮你避坑",
            "{category}怎么选？{brand}{name}详细测评来了",
        ],
        "body": """今天带来一期专业测评：{brand} {name}

基本信息：
- 品牌：{brand}
- 品名：{name}
- 价格：{price}元
- 品类：{category}

外观 & 做工（8/10）
拿到手第一感觉做工扎实，细节处理到位。包装也很用心，整体给人品质感。

功能 & 特点（9/10）
{features}

这些功能对于{target_audience}来说非常实用，日常{use_scenario}完全够用。

实际体验（8.5/10）
我连续使用了 30 天，整体感受如下：
- 上手难度低，几分钟就能熟练使用
- 耐用性不错，高频使用也没有磨损
- 便携性好，收纳方便

优点总结：
1. 性价比高，{price}元这个价位很能打
2. 功能全面，满足{target_audience}的核心需求
3. 品质可靠，{brand}品控有保障

不足之处：
1. 配色选择较少
2. 说明书可以更详细一些

综合评分：8.5/10
推荐指数：强烈推荐

适合人群：{target_audience}
购买建议：如果预算在{price}元左右，这款是同价位的优选。

#测评 #{category} #运动装备测评 #{name} #{brand}""",
    },
    "教程文": {
        "description": "实用教程+产品植入，适合引导转化",
        "titles": [
            "新手必看！用{name}的正确打开方式，附完整训练计划",
            "{category}怎么练？手把手教你用{brand}{name}高效训练",
            "跟着练！{name}入门到进阶全套动作教程",
            "居家健身｜用一个{name}练全身，7天训练计划分享",
            "零基础也能练！{name}使用教程+避坑指南",
        ],
        "body": """今天分享一套超实用的{category}训练教程！用到的器材就是{brand} {name}。

为什么选这款？
{features}
对于{target_audience}来说特别友好，而且{price}元的价格也很合适。

适用场景：{use_scenario}

入门动作（每组15次，做3组）：

动作一：基础训练
- 要点：保持核心收紧，动作缓慢控制
- 呼吸：发力时呼气，还原时吸气
- 常见错误：不要借力摇晃

动作二：进阶训练
- 要点：在基础动作上增加幅度
- 建议：新手可以适当减少次数
- 小贴士：感受目标肌群发力

动作三：综合训练
- 要点：组合动作，提升心率
- 建议：根据自身情况调整节奏

每周训练计划：
- 周一/三/五：基础 + 进阶（30分钟）
- 周二/四：综合训练（20分钟）
- 周六/日：拉伸放松

注意事项：
1. 运动前热身5分钟
2. 量力而行，循序渐进
3. 保持正确姿势，避免受伤
4. 坚持才是最重要的！

这套计划我自己跟练了一个月，效果真的很明显。{brand} {name}用起来手感很好，推荐入手！

#健身教程 #{category}教程 #居家健身 #运动打卡 #{name}""",
    },
    "对比文": {
        "description": "同类产品对比，突出目标产品优势",
        "titles": [
            "{category}大横评！5款热门产品对比，{brand}竟然赢了",
            "花了2000块买了4款{category}，最推荐的居然是{price}元的{name}",
            "{category}怎么选不踩坑？热门款对比，这款性价比最高",
            "别再乱买{category}了！对比了市面主流款，推荐这一款",
            "{name} vs 其他品牌｜真实对比，选错浪费钱",
        ],
        "body": """想买{category}但不知道怎么选？今天做一个详细的对比分析！

我对比了市面上几款热门的{category}，从价格、材质、功能、体验四个维度来评分。

对比产品：
A. {brand} {name} — {price}元 ★★★★★
B. 某品牌A基础款 — 价格略低 ★★★☆
C. 某品牌B进阶款 — 价格较高 ★★★★
D. 某品牌C网红款 — 价格中等 ★★★

对比维度一：价格性价比
{brand} {name}定价{price}元，在同类产品中属于高性价比选择。相比某些网红款溢价严重，这款价格很实在。

对比维度二：功能特点
{brand} {name}的核心优势：
{features}
其他几款在功能上各有侧重，但综合来看{brand}覆盖面最广。

对比维度三：适用人群
{brand} {name}特别适合{target_audience}，覆盖{use_scenario}等场景。通用性比其他几款更好。

对比维度四：使用体验
实际使用下来，{brand} {name}的手感和品质感是最好的，细节处理也更到位。

最终推荐：
- 预算充足追求极致：选C
- 追求性价比（强烈推荐）：选A（{brand} {name}）
- 入门尝鲜：选B

综合来看，{brand} {name}是最均衡的选择，{price}元买到这个品质，性价比无敌！

#{category}测评 #产品对比 #运动装备怎么选 #{name} #好物推荐""",
    },
    "日常分享": {
        "description": "生活化的运动日常，软植入产品",
        "titles": [
            "下班后的1小时运动日常｜我的{category}分享",
            "vlog｜和我一起运动的一天，{name}太好用了",
            "自律打卡第30天！分享我的运动好搭档{name}",
            "租房也能练！我的居家健身角布置 ft.{brand}{name}",
            "运动改变生活｜分享我坚持健身3个月的变化",
        ],
        "body": """分享一下我最近的运动日常～

其实我也不是什么健身达人，就是普普通通的{target_audience}，想让自己更健康一点。

三个月前开始坚持运动，慢慢养成了习惯。今天就分享一下我的日常～

我的运动时间：
一般下班后或者周末，找个空闲时间练30-40分钟。不追求高强度，重要的是坚持。

我的装备：
最常用的就是{brand} {name}，当初花{price}元入手的，现在觉得真的买对了！

{features}

我一般在{use_scenario}的时候用它，特别方便。

我的一天运动流程：
1. 换上运动服，放一首喜欢的歌
2. 热身拉伸5分钟
3. 用{name}做训练20-30分钟
4. 拉伸放松5分钟
5. 冲个澡，美美结束

坚持3个月的变化：
- 体态明显改善了
- 精神状态好了很多
- 睡眠质量提升
- 整个人更自信了

给同样想开始运动的姐妹/兄弟一些建议：
1. 不要一开始就上高强度，循序渐进
2. 选一个好用的器材很重要，{name}就挺好
3. 找到自己喜欢的运动方式
4. 不要给自己太大压力，享受过程

运动真的会改变一个人，一起加油吧！

#运动日常 #健身打卡 #自律生活 #{category} #{name}""",
    },
}


def get_template_types():
    """返回所有模板类型及描述"""
    return [
        {"type": t, "description": v["description"]}
        for t, v in TEMPLATES.items()
    ]


def generate_content(product, template_type=None, title_index=0):
    """为产品生成指定模板的文案"""
    if template_type and template_type in TEMPLATES:
        types = [template_type]
    else:
        types = list(TEMPLATES.keys())

    results = []
    for t in types:
        tmpl = TEMPLATES[t]
        titles = [_fmt(title, product) for title in tmpl["titles"]]
        body = _fmt(tmpl["body"], product)
        idx = min(title_index, len(titles) - 1)
        results.append({
            "template_type": t,
            "description": tmpl["description"],
            "titles": titles,
            "selected_title": titles[idx],
            "content": body,
        })
    return results


def generate_single(product, template_type, title_index=0):
    """生成单个模板的文案"""
    if template_type not in TEMPLATES:
        return None
    tmpl = TEMPLATES[template_type]
    titles = [_fmt(title, product) for title in tmpl["titles"]]
    body = _fmt(tmpl["body"], product)
    idx = min(title_index, len(titles) - 1)
    return {
        "template_type": template_type,
        "description": tmpl["description"],
        "titles": titles,
        "selected_title": titles[idx],
        "content": body,
    }
