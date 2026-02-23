# -*- coding: utf-8 -*-
"""
内容日历服务
"""

import calendar as cal
from datetime import datetime, date

from models.database import (
    calendar_list,
    calendar_create,
    calendar_update,
    calendar_delete,
)


def get_month_calendar(year=None, month=None):
    """获取指定月份的日历数据"""
    today = date.today()
    year = year or today.year
    month = month or today.month

    # 获取该月排期
    events = calendar_list(year, month)

    # 按日期分组
    events_by_date = {}
    for e in events:
        d = e["scheduled_date"]
        if d not in events_by_date:
            events_by_date[d] = []
        events_by_date[d].append(e)

    # 生成月历网格
    month_cal = cal.monthcalendar(year, month)
    weeks = []
    for week in month_cal:
        week_data = []
        for day in week:
            if day == 0:
                week_data.append({"day": 0, "events": [], "is_today": False})
            else:
                date_str = f"{year}-{month:02d}-{day:02d}"
                is_today = (year == today.year and month == today.month and day == today.day)
                week_data.append({
                    "day": day,
                    "date": date_str,
                    "events": events_by_date.get(date_str, []),
                    "is_today": is_today,
                })
        weeks.append(week_data)

    # 上个月/下个月
    if month == 1:
        prev_year, prev_month = year - 1, 12
    else:
        prev_year, prev_month = year, month - 1

    if month == 12:
        next_year, next_month = year + 1, 1
    else:
        next_year, next_month = year, month + 1

    return {
        "year": year,
        "month": month,
        "month_name": f"{year}年{month}月",
        "weeks": weeks,
        "events": events,
        "prev": {"year": prev_year, "month": prev_month},
        "next": {"year": next_year, "month": next_month},
        "today": today.isoformat(),
    }


def add_event(data):
    """新增排期"""
    return calendar_create(data)


def update_event(eid, data):
    """更新排期"""
    calendar_update(eid, data)


def remove_event(eid):
    """删除排期"""
    calendar_delete(eid)
