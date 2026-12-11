from flask import Flask

app = Flask(__name__)


@app.route("/")
def index():
    return "校园失物招领平台 · 首页"


if __name__ == "__main__":
    app.run(debug=True, port=5002)
