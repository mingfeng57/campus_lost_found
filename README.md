# 校园失物招领平台

《程序设计与系统开发（Python）》实验 8 · 实验四 作品。

中国传媒大学校园内的失物招领信息平台：捡到东西可以发布招领，丢了东西可以发布寻物启事，失主可以在线认领并留下联系方式。

## 功能

| 功能 | 说明 |
|---|---|
| 失物列表 | 卡片展示全部信息，支持按「待认领 / 已认领」和物品类别筛选 |
| 信息详情 | 展示单条信息的完整内容、发布者联系方式 |
| 发布信息 | 表单一共 7 个字段，五项服务端校验 |
| 在线认领 | 填写姓名、学号、手机号认领，已认领的条目禁止重复认领 |
| JSON 接口 | `/api/items` 返回结构化数据，便于其他系统对接 |

## 目录结构

```
campus_lost_found/
├── app.py                  # 全部路由与数据读写
├── data/
│   └── items.json          # 失物数据（JSON 文件存储）
└── templates/
    ├── base.html           # 母版：导航、样式、flash 提示
    ├── index.html          # 列表页（含筛选）
    ├── detail.html         # 详情页
    ├── claim.html          # 认领表单
    ├── publish.html        # 发布表单
    └── 404.html            # 未找到页面
```

## 运行方式

```powershell
py -m pip install flask
py app.py
```

浏览器打开 http://127.0.0.1:5002

## 路由表

| 路由 | 方法 | 说明 |
|---|---|---|
| `/` | GET | 失物列表，支持 `?status=open/claimed`、`?category=类别` |
| `/item/<id>` | GET | 信息详情 |
| `/item/<id>/claim` | GET / POST | 认领表单与提交 |
| `/publish` | GET / POST | 发布表单与提交 |
| `/api/items` | GET | JSON 接口，支持 `?status=`、`?category=` |

## 数据字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `id` | int | 唯一编号，详情页和认领靠它定位 |
| `type` | string | `lost` 寻物启事 / `found` 失物招领 |
| `name` | string | 物品名称，不超过 20 字 |
| `category` | string | 证件卡片 / 电子产品 / 生活用品 / 学习用品 / 其他 |
| `place` | string | 拾获或丢失地点 |
| `date` | string | 日期，格式 `YYYY-MM-DD` |
| `contact` | string | 发布者手机号，11 位 |
| `desc` | string | 物品描述，至少 5 字 |
| `status` | string | `open` 待认领 / `claimed` 已认领 |
| `claimer` | object | 认领人信息，未认领时为 `null` |

## 表单校验规则

发布表单：

1. 物品名称不能为空，且不超过 20 个字
2. 地点不能为空
3. 联系方式必须是 11 位数字
4. 日期必须是合法的 `YYYY-MM-DD`
5. 描述至少 5 个字

认领表单：

1. 姓名不能为空
2. 学号必须是 11 位数字
3. 手机号必须是 11 位数字
4. 已认领的条目禁止重复认领

## 分工

| 成员 | 负责内容 |
|---|---|
| WCF | 母版与样式、列表页与筛选、详情页与在线认领、JSON 接口、README |
| WYQ | 发布页模板、发布表单校验 |

## 开发约定

- 所有改动在各自分支（`feature-wcf` / `feature-wyq`）上完成，禁止直接提交 main
- 提交信息使用 `feat` / `fix` / `docs` / `merge` 前缀
- 分支完成后通过 Pull Request 提交，经对方审查后合并

## 常见问题

| 现象 | 原因 | 处理 |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | 未安装 Flask | `py -m pip install flask` |
| `python` 不是内部或外部命令 | 解释器未加入 PATH | 改用 `py` 启动器执行 |
| `OSError: [Errno 10048] address already in use` | 5002 端口被占用 | 关闭旧进程或改端口 |
| 首页显示「共 0 条」 | `data/items.json` 语法错误或路径不对 | 用 `json.load` 自检文件，逗号与括号最易出错 |
| JSON 接口中文显示为 `\u5e7f` | Flask 3 默认转义非 ASCII | `app.json.ensure_ascii = False` |
| 页面 404 但文件存在 | 模板未放在 `templates/` 下 | 检查目录名与大小写 |
| `git push` 报 403 | 未被邀请为协作者或未接受邀请 | 仓库 Settings → Collaborators 确认 |

## 后续可扩展

- 引入 SQLite 替代 JSON 文件，支持并发写入
- 增加图片上传，存放于 `static/uploads/`
- 增加按地点、时间范围的高级筛选
- 认领成功后发送通知（短信或邮件）

