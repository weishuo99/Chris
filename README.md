# 青少年网络使用测评 · 飞书多维表格版（Node 后端）

问卷提交后直接写入**飞书多维表格**，管理端在飞书表格里实时查看；同时自带本地管理后台（`/admin`）作为兜底。
纯 Node 标准库，**零外部依赖**，可部署到任意 Node 平台（Render / Railway / VPS）。

---

## 一、目录结构

```
测评后台/
├── index.html          # 问卷页（手机/电脑浏览器直接作答）
├── admin.html          # 本地管理后台（/admin，兜底用；飞书配置后直读飞书）
├── server.js           # Node 服务：托管页面 + 提交写飞书
├── setup-bitable.js     # 飞书建表脚本：自动创建所需字段
├── package.json        # 零依赖，start = node server.js
├── Procfile            # 部署用：web: node server.js
├── render.yaml         # Render 一键部署配置
├── .env.example        # 环境变量模板
└── data/               # 本地回落数据（未配飞书时）
```

## 二、飞书一侧准备（一次性）

1. 登录 [飞书开放平台](https://open.feishu.cn) → 创建**企业自建应用**（或已有应用）。
2. 应用权限：开通 `bitable:app`（多维表格读写）。
3. 发布应用版本并**申请发布**（企业内可用）。
4. 在飞书新建一个**多维表格**（这就是你的管理后台），把上面的自建应用（机器人）加为**可编辑协作者**。
5. 复制该多维表格 URL 中 `/base/` 后的 `app_token`。

## 三、本地运行

```bash
cd 测评后台
cp .env.example .env          # 填入 FEISHU_APP_ID / APP_SECRET / APP_TOKEN
node setup-bitable.js         # 自动创建字段（含 姓名/Q1~Q20/三维度/总分/等级…）
node server.js
```

- 问卷页：http://localhost:3000/
- 管理后台：http://localhost:3000/admin
- 手机作答：同 WiFi 下把 `localhost` 换成电脑局域网 IP（如 `http://192.168.1.20:3000`）

> 未配置飞书凭证时，服务自动回落到本地 `data/results.json`，`/admin` 仍可查看，不会丢数据。

## 四、部署到 Node 平台（以 Render 为例，免费）

1. 把 `测评后台/` 整个目录推到 GitHub 仓库。
2. Render 新建 **Blueprint** → 选本仓库的 `render.yaml`；或新建 **Web Service** → Build Command 留空、Start Command 填 `node server.js`。
3. 在 Render 的 Environment 里填入四个变量：`FEISHU_APP_ID` / `FEISHU_APP_SECRET` / `FEISHU_APP_TOKEN` / `FEISHU_TABLE_ID`（先本地跑一次 `setup-bitable.js` 拿到 `table_id`）。
4. 部署完成后，Render 会给一个公网地址（如 `https://teen-net-measure.onrender.com`），直接转发即可。
5. 对方作答 → 数据实时进入飞书多维表格 → 你在飞书里查看/筛选/导出。

Railway / VPS 同理：安装 Node 18+，设置同样四个环境变量，`node server.js` 启动。

## 五、数据字段（飞书表）

| 字段 | 类型 | 说明 |
|---|---|---|
| 姓名 / 性别 / 年龄 / 年级 / 测试日期 / 施测人 | 文本 | 基本信息 |
| 总分 | 数字 | 20–100 |
| 等级 | 文本 | 正常水平 / 轻度问题 / 中重度问题 |
| 依赖程度 / 戒断反应 / 功能损害 | 数字 | 三维度分 |
| Q1 … Q20 | 数字 | 逐题得分（1–5） |
| 答案JSON | 文本 | 完整答案 JSON（兜底） |
| 提交时间 | 文本 | ISO 时间 |

## 六、安全与合规

- 飞书凭证仅存服务端环境变量，**前端永远不接触** app_secret。
- 后端用 `tenant_access_token`（应用令牌），适合部署到公网服务器。
- 页面底部固定声明：自研筛查工具，结果仅供参考，不构成临床诊断。
