# -*- coding: utf-8 -*-
"""校园失物招领平台"""
import json
import os

from flask import Flask, render_template

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ITEM_FILE = os.path.join(BASE_DIR, "data", "items.json")

app = Flask(__name__)
app.json.ensure_ascii = False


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
    return render_template("index.html", items=items)


if __name__ == "__main__":
    app.run(debug=True, port=5002)
