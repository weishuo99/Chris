/* =====================================================================
 * 飞书多维表格初始化脚本
 * 作用：在已创建的多维表格里，按测评需要创建字段（列）。
 * 前置：在飞书创建一个多维表格，把本应用（机器人）加为可编辑协作者，
 *       然后将 app_id / app_secret / app_token 写入 .env，运行：node setup-bitable.js
 * 说明：字段已存在会自动跳过，可重复安全运行。
 * ===================================================================== */
const http = require("http");

const FS = {
  appId: process.env.FEISHU_APP_ID || "",
  appSecret: process.env.FEISHU_APP_SECRET || "",
  appToken: process.env.FEISHU_APP_TOKEN || "",
  tableId: process.env.FEISHU_TABLE_ID || ""
};
if (!FS.appId || !FS.appSecret || !FS.appToken) {
  console.error("缺少环境变量：FEISHU_APP_ID / FEISHU_APP_SECRET / FEISHU_APP_TOKEN\n请先复制 .env.example 为 .env 并填写。");
  process.exit(1);
}

const FIELDS = [
  { name: "姓名", type: 1 },
  { name: "性别", type: 1 },
  { name: "年龄", type: 1 },
  { name: "年级", type: 1 },
  { name: "测试日期", type: 1 },
  { name: "施测人", type: 1 },
  { name: "总分", type: 2 },
  { name: "等级", type: 1 },
  { name: "依赖程度", type: 2 },
  { name: "戒断反应", type: 2 },
  { name: "功能损害", type: 2 },
  { name: "提交时间", type: 1 },
  { name: "答案JSON", type: 1 }
];
for (let i = 1; i <= 20; i++) FIELDS.push({ name: "Q" + i, type: 2 });

function req(method, path, body, token) {
  return new Promise((resolve, reject) => {
    const data = body ? JSON.stringify(body) : null;
    const headers = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = "Bearer " + token;
    const opt = { method, hostname: "open.feishu.cn", path, headers };
    if (data) opt.headers["Content-Length"] = Buffer.byteLength(data);
    const r = http.request(opt, res => {
      let buf = ""; res.on("data", c => buf += c);
      res.on("end", () => { try { resolve(JSON.parse(buf)); } catch (e) { reject(new Error(buf)); } });
    });
    r.on("error", reject);
    if (data) r.write(data);
    r.end();
  });
}

(async () => {
  // 1. token
  const t = await req("POST", "/open-apis/auth/v3/tenant_access_token/internal",
    { app_id: FS.appId, app_secret: FS.appSecret });
  if (t.code !== 0) { console.error("获取 token 失败:", JSON.stringify(t)); process.exit(1); }
  const token = t.tenant_access_token;

  // 2. 解析 table_id
  let tableId = FS.tableId;
  if (!tableId) {
    const tbl = await req("GET", `/open-apis/bitable/v1/apps/${FS.appToken}/tables?page_size=20`, null, token);
    if (!tbl.data || !tbl.data.items || !tbl.data.items.length) { console.error("未找到数据表"); process.exit(1); }
    tableId = tbl.data.items[0].table_id;
    console.log("自动选用数据表 table_id =", tableId);
  }

  // 3. 现有字段，跳过重复
  const exist = await req("GET", `/open-apis/bitable/v1/apps/${FS.appToken}/tables/${tableId}/fields?page_size=200`, null, token);
  const existNames = new Set(((exist.data && exist.data.items) || []).map(f => f.field_name));

  // 4. 逐个创建
  let created = 0, skipped = 0;
  for (const f of FIELDS) {
    if (existNames.has(f.name)) { skipped++; continue; }
    const r = await req("POST", `/open-apis/bitable/v1/apps/${FS.appToken}/tables/${tableId}/fields`,
      { fields: [{ field_name: f.name, type: f.type }] }, token);
    if (r.code === 0) { created++; console.log("  + 已创建字段:", f.name); }
    else { console.warn("  ! 创建失败:", f.name, JSON.stringify(r).slice(0, 120)); }
    await new Promise(r => setTimeout(r, 200)); // 避免飞书限流
  }

  console.log(`\n完成：新建 ${created} 个字段，跳过 ${skipped} 个已存在字段。`);
  console.log("\n请确认 .env / 平台环境变量包含：");
  console.log("  FEISHU_APP_TOKEN=" + FS.appToken);
  console.log("  FEISHU_TABLE_ID=" + tableId);
  console.log("  FEISHU_APP_ID=" + FS.appId);
  console.log("  FEISHU_APP_SECRET=（已设置，不回显）\n");
  console.log("启动服务：node server.js  →  http://localhost:" + (process.env.PORT || 3000));
})().catch(e => { console.error("初始化失败:", e.message); process.exit(1); });
