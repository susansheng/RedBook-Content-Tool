# -*- coding: utf-8 -*-
"""
选品分析服务
基于预设品类数据提供分析和推荐
"""

from models.database import category_list, category_create, category_delete


def get_analysis():
    """获取品类分析数据"""
    categories = category_list()

    if not categories:
        return {"categories": [], "top_picks": [], "summary": {}}

    # 按推荐指数排序
    sorted_cats = sorted(categories, key=lambda x: x["recommend_index"], reverse=True)

    # 热度最高的 3 个
    top_picks = sorted_cats[:3]

    # 上升趋势的品类
    rising = [c for c in categories if c["trend"] == "上升"]

    # 低竞争品类
    low_comp = [c for c in categories if c["competition"] == "低"]

    summary = {
        "total_categories": len(categories),
        "avg_heat": round(sum(c["heat_score"] for c in categories) / len(categories), 1),
        "rising_count": len(rising),
        "low_competition_count": len(low_comp),
        "best_pick": top_picks[0]["category_name"] if top_picks else "暂无",
    }

    return {
        "categories": categories,
        "top_picks": top_picks,
        "rising": rising,
        "low_competition": low_comp,
        "summary": summary,
    }


def add_category(data):
    """新增品类"""
    category_create(data)


def remove_category(cid):
    """删除品类"""
    category_delete(cid)
