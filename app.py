# -*- coding: utf-8 -*-
"""校园失物招领平台"""
import json
import os

from flask import Flask, render_template, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ITEM_FILE = os.path.join(BASE_DIR, "data", "items.json")

app = Flask(__name__)
app.json.ensure_ascii = False
CATEGORIES = ["证件卡片", "电子产品", "生活用品", "学习用品", "其他"]


def load_items():
    """读取失物数据；文件不存在或损坏时返回空列表"""
    if not os.path.exists(ITEM_FILE):
        return []
    try:
        with open(ITEM_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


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


if __name__ == "__main__":
    app.run(debug=True, port=5002)
