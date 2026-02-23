# -*- coding: utf-8 -*-
import sqlite3
import os
from config import DATABASE_PATH, DATA_DIR


def get_db():
    """获取数据库连接"""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """初始化数据库表"""
    conn = get_db()
    cursor = conn.cursor()

    # 产品信息表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT DEFAULT '',
            price REAL DEFAULT 0,
            features TEXT DEFAULT '',
            target_audience TEXT DEFAULT '',
            use_scenario TEXT DEFAULT '',
            category TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 生成的文案表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS generated_contents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            template_type TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            is_favorite INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        )
    """)

    # 品类热度表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS category_trends (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE,
            heat_score INTEGER DEFAULT 0,
            search_volume INTEGER DEFAULT 0,
            competition TEXT DEFAULT '中等',
            trend TEXT DEFAULT '稳定',
            recommendation TEXT DEFAULT '',
            recommend_index REAL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # 内容日历表
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS content_calendar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            scheduled_date TEXT NOT NULL,
            product_id INTEGER,
            content_id INTEGER,
            status TEXT DEFAULT '待发布',
            notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE SET NULL,
            FOREIGN KEY (content_id) REFERENCES generated_contents(id) ON DELETE SET NULL
        )
    """)

    conn.commit()

    # 初始化预设品类数据
    _init_default_categories(conn)
    conn.close()


def _init_default_categories(conn):
    """插入预设品类热度数据（如果不存在）"""
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM category_trends")
    if cursor.fetchone()[0] > 0:
        return

    defaults = [
        ("瑜伽垫", 92, 185000, "高", "上升", "爆款品类，女性用户多，适合种草文和教程文", 9.2),
        ("跳绳", 88, 156000, "中等", "上升", "减脂刚需，客单价低易转化，适合对比文", 8.8),
        ("哑铃", 85, 142000, "高", "稳定", "经典品类，男女通用，适合测评文", 8.0),
        ("弹力带", 82, 128000, "中等", "上升", "新兴品类，便携卖点强，适合日常分享", 8.5),
        ("泡沫轴", 75, 96000, "低", "稳定", "蓝海品类，竞争小利润高，适合教程文", 7.8),
        ("健腹轮", 78, 108000, "中等", "下降", "需求稳定但内容同质化严重，需差异化", 6.5),
        ("壶铃", 70, 78000, "低", "上升", "小众但增长快，适合专业向内容", 7.5),
        ("拉力器", 73, 88000, "低", "稳定", "居家健身刚需，性价比卖点突出", 7.2),
    ]

    cursor.executemany(
        """INSERT INTO category_trends
           (category_name, heat_score, search_volume, competition, trend, recommendation, recommend_index)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        defaults,
    )
    conn.commit()


# ---- 产品 CRUD ----

def product_create(data):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO products (name, brand, price, features, target_audience, use_scenario, category)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            data["name"],
            data.get("brand", ""),
            data.get("price", 0),
            data.get("features", ""),
            data.get("target_audience", ""),
            data.get("use_scenario", ""),
            data.get("category", ""),
        ),
    )
    conn.commit()
    pid = cursor.lastrowid
    conn.close()
    return pid


def product_list():
    conn = get_db()
    rows = conn.execute("SELECT * FROM products ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def product_get(pid):
    conn = get_db()
    row = conn.execute("SELECT * FROM products WHERE id = ?", (pid,)).fetchone()
    conn.close()
    return dict(row) if row else None


def product_delete(pid):
    conn = get_db()
    conn.execute("DELETE FROM products WHERE id = ?", (pid,))
    conn.commit()
    conn.close()


# ---- 生成内容 CRUD ----

def content_save(data):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO generated_contents (product_id, template_type, title, content, is_favorite)
           VALUES (?, ?, ?, ?, ?)""",
        (
            data["product_id"],
            data["template_type"],
            data["title"],
            data["content"],
            data.get("is_favorite", 0),
        ),
    )
    conn.commit()
    cid = cursor.lastrowid
    conn.close()
    return cid


def content_list(product_id=None):
    conn = get_db()
    if product_id:
        rows = conn.execute(
            """SELECT gc.*, p.name as product_name FROM generated_contents gc
               LEFT JOIN products p ON gc.product_id = p.id
               WHERE gc.product_id = ? ORDER BY gc.created_at DESC""",
            (product_id,),
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT gc.*, p.name as product_name FROM generated_contents gc
               LEFT JOIN products p ON gc.product_id = p.id
               ORDER BY gc.created_at DESC"""
        ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def content_toggle_favorite(cid):
    conn = get_db()
    conn.execute(
        "UPDATE generated_contents SET is_favorite = 1 - is_favorite WHERE id = ?",
        (cid,),
    )
    conn.commit()
    conn.close()


def content_delete(cid):
    conn = get_db()
    conn.execute("DELETE FROM generated_contents WHERE id = ?", (cid,))
    conn.commit()
    conn.close()


# ---- 品类热度 CRUD ----

def category_list():
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM category_trends ORDER BY recommend_index DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def category_create(data):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT OR REPLACE INTO category_trends
           (category_name, heat_score, search_volume, competition, trend, recommendation, recommend_index)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (
            data["category_name"],
            data.get("heat_score", 0),
            data.get("search_volume", 0),
            data.get("competition", "中等"),
            data.get("trend", "稳定"),
            data.get("recommendation", ""),
            data.get("recommend_index", 0),
        ),
    )
    conn.commit()
    conn.close()


def category_delete(cid):
    conn = get_db()
    conn.execute("DELETE FROM category_trends WHERE id = ?", (cid,))
    conn.commit()
    conn.close()


# ---- 内容日历 CRUD ----

def calendar_list(year=None, month=None):
    conn = get_db()
    query = """SELECT cc.*, p.name as product_name, gc.title as content_title
               FROM content_calendar cc
               LEFT JOIN products p ON cc.product_id = p.id
               LEFT JOIN generated_contents gc ON cc.content_id = gc.id"""
    params = []
    if year and month:
        query += " WHERE cc.scheduled_date LIKE ?"
        params.append(f"{year}-{month:02d}%")
    query += " ORDER BY cc.scheduled_date ASC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def calendar_create(data):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO content_calendar (title, scheduled_date, product_id, content_id, status, notes)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            data["title"],
            data["scheduled_date"],
            data.get("product_id"),
            data.get("content_id"),
            data.get("status", "待发布"),
            data.get("notes", ""),
        ),
    )
    conn.commit()
    cid = cursor.lastrowid
    conn.close()
    return cid


def calendar_update(cid, data):
    conn = get_db()
    fields = []
    values = []
    for key in ("title", "scheduled_date", "product_id", "content_id", "status", "notes"):
        if key in data:
            fields.append(f"{key} = ?")
            values.append(data[key])
    if fields:
        values.append(cid)
        conn.execute(
            f"UPDATE content_calendar SET {', '.join(fields)} WHERE id = ?", values
        )
        conn.commit()
    conn.close()


def calendar_delete(cid):
    conn = get_db()
    conn.execute("DELETE FROM content_calendar WHERE id = ?", (cid,))
    conn.commit()
    conn.close()


# ---- 统计 ----

def get_stats():
    conn = get_db()
    stats = {
        "product_count": conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
        "content_count": conn.execute("SELECT COUNT(*) FROM generated_contents").fetchone()[0],
        "favorite_count": conn.execute(
            "SELECT COUNT(*) FROM generated_contents WHERE is_favorite = 1"
        ).fetchone()[0],
        "calendar_pending": conn.execute(
            "SELECT COUNT(*) FROM content_calendar WHERE status = '待发布'"
        ).fetchone()[0],
        "calendar_published": conn.execute(
            "SELECT COUNT(*) FROM content_calendar WHERE status = '已发布'"
        ).fetchone()[0],
    }
    conn.close()
    return stats
