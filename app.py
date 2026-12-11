# -*- coding: utf-8 -*-
"""校园失物招领平台"""
import json
import os
from datetime import datetime

from flask import (Flask, abort, flash, redirect, render_template, request,
                   url_for)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ITEM_FILE = os.path.join(BASE_DIR, "data", "items.json")

app = Flask(__name__)
app.secret_key = "cuc-lost-found-secret"
app.json.ensure_ascii = False
CATEGORIES = ["证件卡片", "电子产品", "生活用品", "学习用品", "其他"]  # 用于发布表单下拉与列表筛选

@app.template_filter("mask_phone")
def mask_phone(value):
    """联系方式脱敏：11 位手机号只保留前 3 位和后 4 位"""
    text = str(value or "")
    if len(text) == 11 and text.isdigit():
        return text[:3] + "****" + text[-4:]
    return text

def load_items():
    """读取失物数据；文件不存在或损坏时返回空列表"""
    if not os.path.exists(ITEM_FILE):
        return []
    try:
        with open(ITEM_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_items(items):
    with open(ITEM_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)


def next_id(items):
    """新记录的编号：现有最大编号加 1"""
    return max((i["id"] for i in items), default=0) + 1


def is_valid_date(value):
    """日期必须是 YYYY-MM-DD 格式"""
    try:
        datetime.strptime(value, "%Y-%m-%d")
        return True
    except ValueError:
        return False


@app.route("/")
def index():
    items = load_items()
    status = request.args.get("status", "all")
    category = request.args.get("category", "all")

    if status in ("open", "claimed"):
        items = [i for i in items if i["status"] == status]
    if category in CATEGORIES:
        items = [i for i in items if i["category"] == category]

    items = sorted(items, key=lambda i: i["id"], reverse=True)
    return render_template("index.html", items=items, status=status,
                           category=category, categories=CATEGORIES)


@app.route("/item/<int:item_id>")
def detail(item_id):
    items = load_items()
    item = next((i for i in items if i["id"] == item_id), None)
    if item is None:
        abort(404)
    return render_template("detail.html", item=item)


@app.route("/item/<int:item_id>/claim", methods=["GET", "POST"])
def claim(item_id):
    items = load_items()
    item = next((i for i in items if i["id"] == item_id), None)
    if item is None:
        abort(404)

    if item["status"] == "claimed":
        flash("这条信息已经被认领了，不用重复提交。", "error")
        return redirect(url_for("detail", item_id=item_id))

    if request.method == "POST":
        form = request.form
        name = form.get("name", "").strip()
        sid = form.get("student_id", "").strip()
        phone = form.get("phone", "").strip()

        error = None
        if not name:
            error = "请填写认领人姓名"
        elif len(sid) != 11 or not sid.isdigit():
            error = "学号应为 11 位数字"
        elif len(phone) != 11 or not phone.isdigit():
            error = "手机号应为 11 位数字"

        if error:
            flash("认领失败：" + error, "error")
            return render_template("claim.html", item=item, form=form)

        item["status"] = "claimed"
        item["claimer"] = {"name": name, "student_id": sid, "phone": phone}
        save_items(items)
        flash("认领成功！请在 3 日内凭学生证到学生事务中心领取。", "success")
        return redirect(url_for("detail", item_id=item_id))

    return render_template("claim.html", item=item, form=None)


@app.route("/publish", methods=["GET", "POST"])
def publish():
    if request.method == "POST":
        form = request.form
        name = form.get("name", "").strip()
        item_type = form.get("type", "").strip()
        category = form.get("category", "").strip()
        place = form.get("place", "").strip()
        date = form.get("date", "").strip()
        contact = form.get("contact", "").strip()
        desc = form.get("desc", "").strip()

        error = None
        if not name:
            error = "请填写物品名称"
        elif len(name) > 30:
            error = "物品名称不能超过 30 个字"
        elif item_type not in ("lost", "found"):
            error = "请选择信息类型"
        elif category not in CATEGORIES:
            error = "请从下拉列表中选择物品类别"
        elif not place:
            error = "请填写地点"
        elif not is_valid_date(date):
            error = "日期格式应为 YYYY-MM-DD"
        elif len(contact) != 11 or not contact.isdigit():
            error = "联系方式应为 11 位手机号"

        if error:
            flash("发布失败：" + error, "error")
            return render_template("publish.html", form=form, categories=CATEGORIES)

        items = load_items()
        items.append({
            "id": next_id(items),
            "type": item_type,
            "name": name,
            "category": category,
            "place": place,
            "date": date,
            "contact": contact,
            "desc": desc,
            "status": "open",
            "claimer": None,
        })
        save_items(items)
        flash("发布成功，信息已出现在列表最前面。", "success")
        return redirect(url_for("index"))

    return render_template("publish.html", form=None, categories=CATEGORIES)


@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.route("/api/items")
def api_items():
    items = load_items()
    status = request.args.get("status")
    category = request.args.get("category")

    if status in ("open", "claimed"):
        items = [i for i in items if i["status"] == status]
    if category in CATEGORIES:
        items = [i for i in items if i["category"] == category]

    return {"code": 0, "count": len(items), "items": items}


if __name__ == "__main__":
    app.run(debug=True, port=5002)
