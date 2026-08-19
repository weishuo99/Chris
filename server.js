/* =====================================================================
 * 青少年网络使用测评 · 轻量自研后端（飞书多维表格版）
 * 纯 Node 标准库，零外部依赖。
 *  - GET  /                → 问卷页
 *  - GET  /admin           → 本地管理后台（飞书未配置时读本地 JSON；配置后直读飞书）
 *  - POST /api/submit      → 写入飞书多维表格（未配置则回落本地 JSON，保证不丢数据）
 *  - GET  /api/results     → 记录列表（飞书 / 本地二选一）
 * 凭证来自环境变量，详见 .env.example
 * ===================================================================== */
const http = require("http");
const fs = require("fs");
const path = require("path");

const PORT = process.env.PORT || 3000;
const ROOT = __dirname;

// 飞书配置（不配置则使用本地 JSON 回落）
const FS = {
  appId: process.env.FEISHU_APP_ID || "",
  appSecret: process.env.FEISHU_APP_SECRET || "",
  appToken: process.env.FEISHU_APP_TOKEN || "",   // 多维表格 app_token（来自表格 URL）
  tableId: process.env.FEISHU_TABLE_ID || "",     // 数据表 table_id；留空则自动取第一张表
};
const FEISHU_ENABLED = !!(FS.appId && FS.appSecret && FS.appToken);

const FEISHU_API = "https://open.feishu.cn";
const DATA_DIR = path.join(ROOT, "data");
const DATA_FILE = path.join(DATA_DIR, "results.json");

/* ----------------- 飞书 token 缓存 ----------------- */
let _token = null;
let _tokenExpire = 0;
function getTenantToken() {
  if (_token && Date.now() < _tokenExpire) return Promise.resolve(_token);
  return feishuRequest("POST", "/open-apis/auth/v3/tenant_access_token/internal",
    { app_id: FS.appId, app_secret: FS.appSecret }, true)
    .then(d => {
      _token = d.tenant_access_token;
      _tokenExpire = Date.now() + (d.expire - 60) * 1000;
      return _token;
    });
}

/* ----------------- 通用飞书请求 ----------------- */
function feishuRequest(method, urlPath, body, noAuth) {
  return new Promise((resolve, reject) => {
    const data = body ? JSON.stringify(body) : null;
    const headers = { "Content-Type": "application/json" };
    const opt = { method, hostname: "open.feishu.cn", path: urlPath, headers };
    if (data) opt.headers["Content-Length"] = Buffer.byteLength(data);
    const req = http.request(opt, res => {
      let buf = "";
      res.on("data", c => buf += c);
      res.on("end", () => {
        try { resolve(JSON.parse(buf)); }
        catch (e) { reject(new Error("JSON 解析失败: " + buf)); }
      });
    });
    req.on("error", reject);
    if (data) req.write(data);
    req.end();
  });
}
function feishuApi(method, urlPath, body) {
  return getTenantToken().then(token =>
    new Promise((resolve, reject) => {
      const data = body ? JSON.stringify(body) : null;
      const headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      };
      const opt = { method, hostname: "open.feishu.cn", path: urlPath, headers };
      if (data) opt.headers["Content-Length"] = Buffer.byteLength(data);
      const req = http.request(opt, res => {
        let buf = "";
        res.on("data", c => buf += c);
        res.on("end", () => {
          try { resolve(JSON.parse(buf)); }
          catch (e) { reject(new Error("JSON 解析失败: " + buf)); }
        });
      });
      req.on("error", reject);
      if (data) req.write(data);
      req.end();
    })
  );
}

/* ----------------- 写记录到飞书 ----------------- */
function resolveTableId() {
  if (FS.tableId) return Promise.resolve(FS.tableId);
  return feishuApi("GET", `/open-apis/bitable/v1/apps/${FS.appToken}/tables?page_size=20`)
    .then(d => {
      if (!d.data || !d.data.items || !d.data.items.length)
        throw new Error("未找到数据表，请在 .env 配置 FEISHU_TABLE_ID");
      return d.data.items[0].table_id;
    });
}
function toFeishuFields(p) {
  const f = {
    "姓名": p.info.name || "未填写",
    "性别": p.info.gender || "",
    "年龄": p.info.age || "",
    "年级": p.info.grade || "",
    "测试日期": p.info.date || "",
    "施测人": p.info.by || "",
    "总分": p.total,
    "等级": p.level || "",
    "依赖程度": p.dims.dep,
    "戒断反应": p.dims.wd,
    "功能损害": p.dims.impair,
    "提交时间": p.submittedAt || new Date().toISOString(),
    "答案JSON": JSON.stringify(p.answers || {})
  };
  for (let i = 1; i <= 20; i++) f["Q" + i] = (p.answers && p.answers[i]) || 0;
  return f;
}
function writeToFeishu(payload) {
  return resolveTableId().then(tid =>
    feishuApi("POST",
      `/open-apis/bitable/v1/apps/${FS.appToken}/tables/${tid}/records`,
      { fields: toFeishuFields(payload) })
  ).then(d => {
    if (d.code !== 0) throw new Error("飞书写入失败: " + JSON.stringify(d));
    return d;
  });
}

/* ----------------- 本地 JSON 回落 ----------------- */
function ensureDataDir() { if (!fs.existsSync(DATA_DIR)) fs.mkdirSync(DATA_DIR, { recursive: true }); }
function readLocal() {
  ensureDataDir();
  if (!fs.existsSync(DATA_FILE)) return [];
  try { return JSON.parse(fs.readFileSync(DATA_FILE, "utf-8")); }
  catch (e) { return []; }
}
function writeLocal(payload) {
  ensureDataDir();
  const list = readLocal();
  const rec = Object.assign({ id: list.length + 1 }, payload);
  list.push(rec);
  fs.writeFileSync(DATA_FILE, JSON.stringify(list, null, 2), "utf-8");
  return rec;
}

/* ----------------- 静态文件 ----------------- */
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".json": "application/json" };
function sendFile(res, file) {
  const p = path.join(ROOT, file);
  if (!fs.existsSync(p)) { res.writeHead(404); res.end("Not found"); return; }
  res.writeHead(200, { "Content-Type": MIME[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
}

/* ----------------- 接口 ----------------- */
function apiSubmit(req, res) {
  let buf = "";
  req.on("data", c => { buf += c; if (buf.length > 1e6) req.destroy(); });
  req.on("end", () => {
    let payload;
    try { payload = JSON.parse(buf); } catch (e) { res.writeHead(400); res.end(JSON.stringify({ ok: false, msg: "JSON 错误" })); return; }
    if (!payload || !payload.total) { res.writeHead(400); res.end(JSON.stringify({ ok: false, msg: "缺少数据" })); return; }

    const finish = (store) => res.writeHead(200, { "Content-Type": "application/json" })
      .end(JSON.stringify({ ok: true, store, id: (payload.id || null) }));

    if (FEISHU_ENABLED) {
      writeToFeishu(payload).then(() => finish("feishu"))
        .catch(err => {
          console.warn("[飞书写入失败，回落本地]", err.message);
          writeLocal(payload);
          finish("local-fallback");
        });
    } else {
      writeLocal(payload);
      finish("local");
    }
  });
}
function apiResults(req, res) {
  if (FEISHU_ENABLED) {
    resolveTableId().then(tid =>
      feishuApi("GET", `/open-apis/bitable/v1/apps/${FS.appToken}/tables/${tid}/records?page_size=100`)
    ).then(d => {
      const items = (d.data && d.data.items) || [];
      const list = items.map((r, i) => {
        const f = r.fields || {};
        const answers = {};
        for (let i = 1; i <= 20; i++) answers[i] = f["Q" + i] || 0;
        try { Object.assign(answers, JSON.parse(f["答案JSON"] || "{}")); } catch (e) {}
        return {
          id: i + 1,
          info: { name: f["姓名"], gender: f["性别"], age: f["年龄"], grade: f["年级"], date: f["测试日期"], by: f["施测人"] },
          dims: { dep: f["依赖程度"], wd: f["戒断反应"], impair: f["功能损害"] },
          total: f["总分"], level: f["等级"], submittedAt: f["提交时间"], answers
        };
      });
      res.writeHead(200, { "Content-Type": "application/json" });
      res.end(JSON.stringify(list));
    }).catch(err => {
      console.warn("[飞书读取失败，回落本地]", err.message);
      res.writeHead(200, { "Content-Type": "application/json" });
      res.end(JSON.stringify(readLocal()));
    });
  } else {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify(readLocal()));
  }
}

/* ----------------- 路由 ----------------- */
const server = http.createServer((req, res) => {
  const url = req.url.split("?")[0];
  if (req.method === "POST" && url === "/api/submit") return apiSubmit(req, res);
  if (req.method === "GET" && url === "/api/results") return apiResults(req, res);
  if (url === "/" || url === "/index.html") return sendFile(res, "index.html");
  if (url === "/admin" || url === "/admin.html") return sendFile(res, "admin.html");
  sendFile(res, url.slice(1));
});

server.listen(PORT, () => {
  console.log(`青少年网络使用测评服务已启动: http://localhost:${PORT}`);
  console.log(FEISHU_ENABLED ? "存储：飞书多维表格（已配置）" : "存储：本地 JSON（未配置飞书，已启用回落）");
});
