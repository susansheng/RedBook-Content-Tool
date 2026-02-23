# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify, redirect, url_for
from config import SECRET_KEY, DEBUG, PORT
from models.database import (
    init_db,
    product_create,
    product_list,
    product_get,
    product_delete,
    content_save,
    content_list,
    content_toggle_favorite,
    content_delete,
    get_stats,
)
from services.content_generator import generate_content, generate_single, get_template_types
from services.product_analyzer import get_analysis, add_category, remove_category
from services.calendar_service import (
    get_month_calendar,
    add_event,
    update_event,
    remove_event,
)

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Vercel 环境下也需要初始化数据库
init_db()


# ---- 页面路由 ----

@app.route("/")
def index():
    stats = get_stats()
    return render_template("index.html", stats=stats)


@app.route("/generator")
def generator_page():
    products = product_list()
    templates = get_template_types()
    contents = content_list()
    return render_template(
        "generator.html", products=products, templates=templates, contents=contents
    )


@app.route("/analysis")
def analysis_page():
    data = get_analysis()
    return render_template("analysis.html", data=data)


@app.route("/calendar")
def calendar_page():
    year = request.args.get("year", type=int)
    month = request.args.get("month", type=int)
    cal_data = get_month_calendar(year, month)
    products = product_list()
    contents = content_list()
    return render_template(
        "calendar.html", cal=cal_data, products=products, contents=contents
    )


# ---- 产品 API ----

@app.route("/api/products", methods=["POST"])
def api_product_create():
    data = request.json
    if not data or not data.get("name"):
        return jsonify({"error": "产品名称不能为空"}), 400
    pid = product_create(data)
    return jsonify({"id": pid, "message": "产品添加成功"})


@app.route("/api/products", methods=["GET"])
def api_product_list():
    return jsonify(product_list())


@app.route("/api/products/<int:pid>", methods=["DELETE"])
def api_product_delete(pid):
    product_delete(pid)
    return jsonify({"message": "产品已删除"})


# ---- 内容生成 API ----

@app.route("/api/generate", methods=["POST"])
def api_generate():
    data = request.json
    pid = data.get("product_id")
    template_type = data.get("template_type")
    title_index = data.get("title_index", 0)

    product = product_get(pid)
    if not product:
        return jsonify({"error": "产品不存在"}), 404

    if template_type:
        result = generate_single(product, template_type, title_index)
        if not result:
            return jsonify({"error": "模板类型不存在"}), 400
        results = [result]
    else:
        results = generate_content(product, title_index=title_index)

    return jsonify({"results": results, "product": product})


@app.route("/api/contents", methods=["POST"])
def api_content_save():
    data = request.json
    if not data or not data.get("title") or not data.get("content"):
        return jsonify({"error": "标题和内容不能为空"}), 400
    cid = content_save(data)
    return jsonify({"id": cid, "message": "文案已保存"})


@app.route("/api/contents", methods=["GET"])
def api_content_list():
    pid = request.args.get("product_id", type=int)
    return jsonify(content_list(pid))


@app.route("/api/contents/<int:cid>/favorite", methods=["POST"])
def api_content_favorite(cid):
    content_toggle_favorite(cid)
    return jsonify({"message": "收藏状态已更新"})


@app.route("/api/contents/<int:cid>", methods=["DELETE"])
def api_content_delete(cid):
    content_delete(cid)
    return jsonify({"message": "文案已删除"})


# ---- 选品分析 API ----

@app.route("/api/categories", methods=["POST"])
def api_category_create():
    data = request.json
    if not data or not data.get("category_name"):
        return jsonify({"error": "品类名称不能为空"}), 400
    add_category(data)
    return jsonify({"message": "品类添加成功"})


@app.route("/api/categories/<int:cid>", methods=["DELETE"])
def api_category_delete(cid):
    remove_category(cid)
    return jsonify({"message": "品类已删除"})


# ---- 日历 API ----

@app.route("/api/calendar", methods=["POST"])
def api_calendar_create():
    data = request.json
    if not data or not data.get("title") or not data.get("scheduled_date"):
        return jsonify({"error": "标题和日期不能为空"}), 400
    eid = add_event(data)
    return jsonify({"id": eid, "message": "排期添加成功"})


@app.route("/api/calendar/<int:eid>", methods=["PUT"])
def api_calendar_update(eid):
    data = request.json
    update_event(eid, data)
    return jsonify({"message": "排期已更新"})


@app.route("/api/calendar/<int:eid>", methods=["DELETE"])
def api_calendar_delete(eid):
    remove_event(eid)
    return jsonify({"message": "排期已删除"})


if __name__ == "__main__":
    init_db()
    app.run(debug=DEBUG, port=PORT)
