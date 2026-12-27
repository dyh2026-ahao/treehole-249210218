# 个性化树洞网站 · Web 开发实践期末大作业

- **学号**：249210218
- **姓名**：邓亚豪
- **技术栈**：Python + Flask + SQLite（标准库 sqlite3，无 ORM）
- **访问路径**：`http://127.0.0.1:3000/249210218`（所有功能均挂在学号前缀 `/249210218` 下）

## 一、功能清单（对照作业要求）

| 作业要求 | 实现情况 |
| --- | --- |
| 点赞功能：每条留言下 👍 按钮 + 数字，点击无刷新 +1（AJAX/Fetch） | ✅ 前端 `fetch` 调用点赞接口，局部更新数字，不刷新整页 |
| 输入校验：昵称或内容为空时弹出提示，阻止请求发送 | ✅ 前端 `alert` 提示并 `return`；后端二次校验返回 400 |
| 界面美化：修改 CSS，更换背景/字体/卡片阴影，不沿用原始模板 | ✅ 渐变背景、毛玻璃卡片、圆角阴影、响应式布局 |
| 后端点赞 API 接口 | ✅ `POST /api/messages/<id>/like`，`likes + 1` 并返回最新点赞数 |
| 数据库增加 `likes` 字段存储点赞数 | ✅ `messages` 表含 `likes INTEGER NOT NULL DEFAULT 0` |
| 路由改造：访问路径为 `/你的学号` | ✅ Flask 蓝图（Blueprint）`url_prefix=/249210218`，静态资源同样挂前缀 |
| 记录留言者 IP 并解析归属省份并展示 | ✅ 入库记录 `ip`、`province`；公网 IP 在线接口解析，内网/失败兜底"本地访问/未知" |

## 二、目录结构

```text
TreeHoleFlaskTodo/
├── app.py            # Flask 应用：建表、蓝图路由、点赞、IP 省份解析
├── requirements.txt   # Python 依赖
├── treehole.db       # SQLite 数据库（运行后自动生成）
├── public/
│   ├── index.html    # 首页
│   ├── style.css     # 样式
│   └── script.js      # 前端交互：渲染、校验、点赞、删除
└── docs/             # 课程配套入门讲义（保留）
```

## 三、本地启动

需要 Python 3.9 或更高版本。

```bash
# 1. 安装依赖（只需第一次）
python -m pip install -r requirements.txt

# 2. 启动服务
python app.py
```

浏览器访问：

```text
http://127.0.0.1:3000/249210218
```

> 云平台（如 Render）会注入 `PORT` 环境变量，代码已自动读取 `os.environ.get("PORT", 3000)`。

## 四、接口说明

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/249210218/` | 首页 |
| GET | `/249210218/api/messages` | 留言列表（按 id 倒序） |
| POST | `/249210218/api/messages` | 提交留言，请求体 `{ "nickname": "...", "content": "..." }` |
| POST | `/249210218/api/messages/<id>/like` | 点赞，返回 `{ "likes": n }` |
| DELETE | `/249210218/api/messages/<id>` | 删除留言，不存在返回 404 |

## 五、部署上线

### 方式 A：ngrok 内网穿透（必做）

1. 本地先 `python app.py` 保证服务在 3000 端口运行。
2. 下载安装 ngrok（https://ngrok.com/download）。
3. 执行：

   ```bash
   ngrok http 3000
   ```

4. 复制 ngrok 给出的 `https://xxxx.ngrok-free.app` 公网地址，提交时拼上学号前缀：

   ```text
   https://xxxx.ngrok-free.app/249210218
   ```

### 方式 B：Render / PythonAnywhere（选做）

1. 把代码推送到 GitHub 仓库（`venv`、`__pycache__` 不要上传）。
2. Render 新建 Web Service，选择仓库：
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`python app.py`
3. 部署完成后访问 `https://xxxx.onrender.com/249210218`。
4. PythonAnywhere 可上传代码后，在 Web 配置中把 WSGI 指向 `app:app`，注意学号前缀路径。

> 注意：Render 免费层重启后本地文件系统会重置，数据库留言可能丢失；需要持久化应挂载磁盘或改用外部数据库。

## 六、IP 与省份说明

- 后端优先从 `X-Forwarded-For` 取真实公网 IP（兼容 ngrok / 云平台反向代理），取不到再用 `request.remote_addr`。
- 本地 / 内网地址（`127.0.0.1`、`::1`、`10.*`、`192.168.*`、`172.16–31.*` 等）无法公网解析，标记为"本地访问"。
- 公网 IP 通过 `ip-api.com` 在线接口查询省份；超时或不可达时兜底为"未知"。
- **本地开发时访问者都是本机 IP，省份显示"本地访问"；只有通过公网地址让同学留言后，才会显示真实省份。** 作业要求至少 4 条真实留言并展示省份，需在公网环境下收集。

## 七、AI 使用说明（提交在线表格时可参考）

> 作业要求在在线文档最后一列说明是否使用 AI、用在哪些部分、如何使用。请按实际情况填写，以下为参考表述：

- 是否使用 AI：是。
- 使用部分：Flask 蓝图前缀路由搭建、数据库表结构调整、点赞接口与前端 Fetch 无刷新交互、CSS 页面美化、部署步骤梳理。
- 使用方式：在 AI 助手提供作业要求与原始脚手架后，由 AI 辅助补全后端接口、前端校验与样式；本人逐段阅读代码，在本机安装依赖、启动服务并联调测试留言、校验、点赞、删除、路由等功能，根据报错调整。AI 用于辅助编码与思路梳理，业务逻辑与最终代码由本人确认可运行。

## 八、常见问题（避坑）

1. **CSS / JS 加载不出来**：静态资源挂在 `/249210218` 前缀下，页面用 `<base href="/249210218/">` + 相对路径 `style.css`、`script.js`，不要写成根路径 `/css/...`。
2. **点赞后刷新数字变回原样**：点赞已写入 SQLite，刷新不会丢；若变回说明 `UPDATE` 未提交或连到了另一个数据库文件。
3. **改了建表 SQL 旧库没变化**：`CREATE TABLE IF NOT EXISTS` 不会修改已有表；开发阶段可删除 `treehole.db` 后重启重建。
4. **云端重启后数据丢失**：免费云平台文件系统非持久化，重启会清空数据库，见第五点注意事项。
5. **提交源码包**：打包前删除 `venv`、`__pycache__`；数据库 `treehole.db` 按要求一并打包。

## 九、需本人完成的事项（AI 无法代办）

- ngrok 注册下载与穿透、Render/PythonAnywhere/GitHub 账号部署。
- 通过公网地址收集至少 4 条同学真实留言并展示省份。
- 在线多维表格填写学号、姓名、网站 URL、AI 说明文档链接。
- 源码包上传教学平台。
