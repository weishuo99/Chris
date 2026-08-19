#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从 index.html 提取常量，生成带十章报告展示的管理后台页。"""
import re

src = open('index.html', encoding='utf-8').read()

def extract_const(name):
    start = src.index('const %s = [' % name)
    i = src.index('];', start)
    return src[start:i+2]

consts = "\n".join([
    extract_const('DIMENSIONS'),
    extract_const('OPTIONS'),
    extract_const('QUESTIONS'),
    extract_const('LEVELS'),
])

TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>测评管理后台 · 破茧而出</title>
<style>
  :root{--brand:#1A563A;--brand-2:#2E7D54;--brand-soft:#E7F0EA;--gold:#D48B2C;--gold-soft:#FBF1E0;--bg:#F7F9F8;--card:#fff;--ink:#1F2A24;--ink-2:#5A6B60;--ink-3:#8AA095;--line:#E3EAE5;--danger:#C2493F;--ok:#2E7D54;--warn:#B7791F;}
  *{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;}
  body{background:var(--bg);color:var(--ink);font-size:15px;line-height:1.6;padding:20px;}
  .wrap{max-width:1080px;margin:0 auto;}
  .head{display:flex;align-items:center;gap:12px;margin-bottom:18px;}
  .logo{width:42px;height:42px;border-radius:12px;background:linear-gradient(135deg,var(--brand),var(--brand-2));display:flex;align-items:center;justify-content:center;color:#fff;font-weight:800;font-size:18px;}
  .head h1{font-size:20px;font-weight:800;}
  .head .sub{font-size:12px;color:var(--ink-3);}
  .stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:18px;}
  .stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;}
  .stat b{display:block;font-size:26px;font-weight:800;color:var(--brand);}
  .stat span{font-size:12.5px;color:var(--ink-2);}
  .toolbar{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;gap:10px;flex-wrap:wrap;}
  .toolbar h2{font-size:16px;}
  .btn{border:none;cursor:pointer;font-size:14px;font-weight:600;padding:9px 16px;border-radius:999px;background:var(--brand);color:#fff;font-family:inherit;}
  .btn.ghost{background:transparent;color:var(--brand);border:1.5px solid var(--brand);}
  table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;}
  th,td{padding:11px 12px;text-align:left;font-size:13.5px;border-bottom:1px solid var(--line);}
  th{background:var(--brand-soft);color:var(--brand);font-weight:700;}
  tr:last-child td{border-bottom:none;}
  tr:hover td{background:#F2F7F3;}
  .row-btn{cursor:pointer;color:var(--brand);font-weight:700;text-decoration:underline;}
  .badge{display:inline-block;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;}
  .lv-ok{background:var(--brand-soft);color:var(--ok);}
  .lv-warn{background:var(--gold-soft);color:var(--warn);}
  .lv-high{background:#FBE9E7;color:var(--danger);}
  .empty{text-align:center;color:var(--ink-3);padding:40px;}
  .mask{position:fixed;inset:0;background:rgba(15,32,23,.45);display:none;align-items:flex-start;justify-content:center;padding:30px 14px;overflow:auto;z-index:50;}
  .mask.show{display:flex;}
  .modal{background:#fff;border-radius:16px;max-width:720px;width:100%;padding:24px;box-shadow:0 20px 60px rgba(0,0,0,.25);}
  .modal .close{float:right;cursor:pointer;color:var(--ink-3);font-size:22px;font-weight:700;}
  .ring{width:140px;height:140px;position:relative;margin:6px auto 10px;}
  .ring svg{width:100%;height:100%;transform:rotate(-90deg);}
  .ring .track{fill:none;stroke:#E7ECE8;stroke-width:12;}
  .ring .arc{fill:none;stroke-width:12;stroke-linecap:round;}
  .ring .c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;}
  .ring .c b{font-size:36px;font-weight:800;}
  .ring .c small{font-size:11px;color:var(--ink-3);}
  .center{text-align:center;}
  .dbar{height:10px;background:#E7ECE8;border-radius:99px;overflow:hidden;margin:6px 0 14px;}
  .dbar i{display:block;height:100%;}
  .dimrow{display:flex;justify-content:space-between;font-size:14px;margin-bottom:2px;}
  .advice{background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:14px;font-size:14px;margin-top:12px;}
  .detail-list{margin-top:14px;}
  .detail-list .q{font-size:13px;padding:6px 0;border-bottom:1px dashed var(--line);display:flex;justify-content:space-between;}
  h3.s{font-size:15px;margin:18px 0 8px;display:flex;align-items:center;gap:8px;}
  h3.s::before{content:"";width:4px;height:16px;background:var(--gold);border-radius:2px;}
  /* 十章报告 */
  .report-chapter{background:#fff;border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-bottom:12px;}
  .report-chapter .ch-head{display:flex;align-items:flex-start;gap:12px;margin-bottom:10px;}
  .report-chapter .ch-num{flex:none;width:28px;height:28px;border-radius:50%;background:var(--brand);color:#fff;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center;}
  .report-chapter .ch-title{flex:1;}
  .report-chapter .ch-title b{display:block;font-size:14.5px;font-weight:800;color:var(--ink);}
  .report-chapter .ch-title span{font-size:11.5px;color:var(--ink-3);}
  .report-chapter .ch-body{font-size:13px;color:var(--ink-2);line-height:1.75;}
  .report-chapter .ch-body p{margin-bottom:8px;}
  .report-chapter .ch-body b{color:var(--ink);}
  .ch-tag{display:inline-block;font-size:11px;font-weight:700;padding:4px 10px;border-radius:999px;margin-top:8px;}
  .tag-ok{background:var(--brand-soft);color:var(--ok);}
  .tag-warn{background:var(--gold-soft);color:var(--warn);}
  .tag-high{background:#FBE9E7;color:var(--danger);}
  .tag-info{background:#E8F4FC;color:#1E6F9E;}
  .tag-soft{background:var(--bg);color:var(--ink-2);border:1px solid var(--line);}
  .highlight-list{list-style:none;padding:0;margin:8px 0 4px;}
  .highlight-list li{padding:5px 0 5px 20px;position:relative;}
  .highlight-list li::before{content:"◆";position:absolute;left:0;color:var(--gold);font-size:9px;top:7px;}
  .result-overview{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:10px 0 4px;}
  .overview-item{background:var(--bg);border-radius:10px;padding:10px 6px;text-align:center;border:1px solid var(--line);}
  .overview-item b{display:block;font-size:16px;color:var(--brand);margin-bottom:2px;}
  .overview-item span{font-size:11px;color:var(--ink-2);}
  .report-note{font-size:11.5px;color:var(--ink-3);background:var(--bg);border-left:3px solid var(--gold);padding:8px 12px;border-radius:0 10px 10px 0;margin-top:8px;}
  .plan-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px;}
  .plan-card{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:12px;}
  .plan-card b{display:block;font-size:12.5px;color:var(--brand);margin-bottom:4px;}
  .plan-card span{font-size:12px;color:var(--ink-2);line-height:1.65;}
  @media (max-width:560px){.result-overview{grid-template-columns:1fr 1fr;} .plan-grid{grid-template-columns:1fr;} body{padding:14px;}}
</style>
</head>
<body>
<div class="wrap">
  <div class="head">
    <div class="logo">破茧</div>
    <div><h1>测评管理后台</h1><div class="sub">破茧而出 · 青少年生命成长营 · 自研筛查工具</div></div>
  </div>
  <div class="stats" id="stats"></div>
  <div class="toolbar">
    <h2>测评记录（<span id="cnt">0</span>）</h2>
    <div>
      <button class="btn ghost" onclick="load()">刷新</button>
      <button class="btn" onclick="exportCSV()">导出 CSV</button>
    </div>
  </div>
  <div id="table-box"></div>
</div>

<div class="mask" id="mask" onclick="if(event.target===this)closeModal()">
  <div class="modal" id="modal"></div>
</div>

<script>
__CONSTS__

const levelClass = n => n==='正常水平'?'lv-ok':n==='轻度问题'?'lv-warn':'lv-high';
const fmtTime = iso => { const d=new Date(iso); if(isNaN(d))return iso; const p=x=>(''+x).padStart(2,'0'); return `${d.getFullYear()}-${p(d.getMonth()+1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`; };
const optLabel = s => (OPTIONS.find(o=>o.score===s)||{}).label || s;

function pct(score, full){ return Math.round(score/full*100); }
function avg(arr){ return arr.reduce((a,b)=>a+b,0)/arr.length; }

function generateReportAdmin(dims, total, level, info, answers){
  const dimOrder = DIMENSIONS.slice().sort((a,b)=>pct(dims[b.key],b.full)-pct(dims[a.key],a.full));
  const topDim = dimOrder[0];
  const wdPct = pct(dims.wd, 30);
  const impairPct = pct(dims.impair, 35);
  let mentalRisk, mentalLabel, mentalColor;
  if(wdPct >= 60 || impairPct >= 60){ mentalRisk="高"; mentalLabel="高风险"; mentalColor="tag-high"; }
  else if(wdPct >= 40 || impairPct >= 40){ mentalRisk="中"; mentalLabel="中风险"; mentalColor="tag-warn"; }
  else { mentalRisk="低"; mentalLabel="低风险"; mentalColor="tag-ok"; }
  const learnQs=[14,17,18]; const learnAvg=avg(learnQs.map(n=>answers[n]||1));
  const learnLevel=learnAvg<2.4?"影响较小":(learnAvg<3.6?"中度影响":"影响较明显");
  const familyQs=[15,19]; const familyAvg=avg(familyQs.map(n=>answers[n]||1));
  const familyLevel=familyAvg<2.4?"沟通基本顺畅":(familyAvg<3.6?"沟通需要关注":"沟通明显受阻");
  const relationLevel=familyAvg<2.4?"连接较好":(familyAvg<3.6?"连接松动":"连接紧张");
  const strengths=QUESTIONS.filter(q=>answers[q[1]] && answers[q[1]]<=2).map(q=>q[2]);
  const focusMap={dep:"控制上网时长与使用冲动",wd:"管理离线情绪与替代活动",impair:"修复学习、人际与生活功能"};
  let campClass,campCycle,focusAreas,needReferral;
  if(level.name==="正常水平"){ campClass="成长预备班 / 公开营"; campCycle="3 天体验 + 1 个月线上陪伴"; focusAreas="巩固健康习惯、预防网络依赖、发展线下兴趣"; needReferral=false; }
  else if(level.name==="轻度问题"){ campClass="网络素养工作坊"; campCycle="5 天 4 夜营会 + 3 个月家庭陪跑"; focusAreas="时间管理训练、家庭沟通、学习目标重建"; needReferral=false; }
  else { campClass="深度支持班（小班制）"; campCycle="5 天 4 夜封闭式营会 + 6 个月一对一陪跑"; focusAreas="网络依赖干预、情绪调节、家庭系统修复、学业功能恢复"; needReferral=true; }
  const referral=needReferral||mentalRisk==="高"?
    "建议尽快联系具备资质的心理咨询中心或儿童青少年精神科门诊进行进一步评估与干预。可优先选择当地三甲医院心理科、精神卫生中心青少年门诊，或具有注册心理师资质的专业机构。":
    "当前暂无需医疗转介，但建议持续观察，必要时预约心理咨询师进行 1-2 次评估性访谈。";

  const chapters=[
    {no:"一",title:"基本信息与问题概述",subtitle:"来访原因、核心问题描述、家庭背景概览",
     html:`<p>受测者：<b>${info.name}</b>，${info.gender}，${info.age} 岁，${info.grade}。施测日期：${info.date}，施测来源：${info.by}。</p>
     <p>本次测评聚焦「网络使用与依赖」相关信号。根据 20 题自评结果，当前最突出的领域为 <b>${topDim.name}</b>（得分 ${dims[topDim.key]}/${topDim.full}，占该维度满分的 ${pct(dims[topDim.key],topDim.full)}%），是需要优先关注的方向。</p>
     <div class="result-overview"><div class="overview-item"><b>${dims.dep}</b><span>网络依赖程度</span></div><div class="overview-item"><b>${dims.wd}</b><span>戒断反应</span></div><div class="overview-item"><b>${dims.impair}</b><span>功能损害</span></div></div>
     <span class="ch-tag ${level.cls==='lv-high'?'tag-high':(level.cls==='lv-warn'?'tag-warn':'tag-ok')}">问题优先级：${topDim.name} ＞ ${dimOrder[1].name} ＞ ${dimOrder[2].name}</span>`},
    {no:"二",title:"心理健康评估",subtitle:"情绪状态、焦虑/抑郁风险等级、心理韧性评估",
     html:`<p>本章节基于「戒断反应」与「功能损害」维度中涉及情绪、睡眠、躯体状态的条目进行推断，<b>并非临床心理测评</b>。</p>
     <p>评估结果显示，当前情绪与身心反应风险等级为 <b>${mentalLabel}</b>。当不能上网或被中断时，${wdPct>=60?'个体容易出现明显的心烦、易怒、情绪低落，甚至伴随睡眠或饮食节律紊乱，需要高度重视。':(wdPct>=40?'个体可能出现一定程度的心烦、坐立不安或情绪起伏，建议通过替代活动与情绪调节练习加以改善。':'个体一般能够较好地调节离线状态带来的不适，情绪稳定性较好。')}</p>
     <span class="ch-tag ${mentalColor}">风险等级：${mentalRisk==='高'?'高（建议专业评估）':(mentalRisk==='中'?'中（需关注）':'低')}</span>`},
    {no:"三",title:"网络使用与依赖评估",subtitle:"使用时长、依赖程度、主要沉迷类型分析",
     html:`<p>依据 IAT 修订版三维度结构，对网络依赖程度、戒断反应、功能损害进行综合评估。</p>
     ${DIMENSIONS.map(d=>{const s=dims[d.key],p=pct(s,d.full);return `<div class="dim-bar" style="margin-bottom:10px;"><div class="drow"><span class="dname">${d.name}</span><span class="dscore">得分 <b>${s}</b> / ${d.full}（${p}%）</span></div><div class="dbar"><i style="width:${p}%;background:${d.key==='impair'?'var(--gold)':'var(--brand-2)'}"></i></div></div>`;}).join('')}
     <p style="margin-top:10px;">总体判断：<b>${level.name}</b>。${level.name==='正常水平'?'网络使用处于可控范围，未对生活功能造成明显影响。':(level.name==='轻度问题'?'已出现一定程度的依赖倾向，建议尽早进行网络使用习惯引导。':'依赖、戒断或功能损害信号明显，需要系统性的支持与干预。')}</p>
     <span class="ch-tag tag-info">干预重点：${focusMap[topDim.key]}</span>`},
    {no:"四",title:"学习状态与动机分析",subtitle:"学习态度、动机水平、学业自我效能感",
     html:`<p>本章节依据与学业功能相关的题目（作业被耽误、错过约定、尝试减少但难以做到等）进行推断。</p>
     <p>当前网络使用对学习的干扰程度评估为：<b>${learnLevel}</b>。${learnAvg>=3.6?'网络使用已明显挤占学习与复习时间，学业自我效能感可能受损，需要协助其重建学习目标与时间管理策略。':(learnAvg>=2.4?'网络使用对学习安排存在一定干扰，但尚未完全失控，可通过目标拆解与习惯培养加以改善。':'网络使用对学习的干扰较小，学习动机与自我效能感相对保持稳定。')}</p>
     <ul class="highlight-list"><li>优先改善：建立学习与上网的物理边界（如学习时段手机交由监护人保管）。</li><li>动机激活：从「减少上网」转为「增加线下成就感活动」，提升内在动机。</li><li>家校协同：建议家长与老师同步关注点，避免单方面施压。</li></ul>
     <span class="ch-tag ${learnAvg>=3.6?'tag-high':(learnAvg>=2.4?'tag-warn':'tag-ok')}">学习力提升方向：${learnAvg>=3.6?'学业功能恢复 + 时间管理':(learnAvg>=2.4?'目标拆解 + 习惯培养':'保持节奏 + 预防风险')}</span>`},
    {no:"五",title:"家庭功能评估",subtitle:"家庭沟通模式、角色分工、情感表达方式",
     html:`<p class="report-note">提示：本量表未直接测量家庭功能，以下分析基于「网络使用是否减少家人相处时间」「家人是否反馈上网过多」等条目推断，供参考。</p>
     <p>家庭沟通功能评估为：<b>${familyLevel}</b>。${familyAvg>=3.6?'家庭内部围绕网络使用的冲突较频繁，亲子之间可能陷入「管制—对抗」的循环，需要调整沟通策略与家庭规则。':(familyAvg>=2.4?'家庭沟通存在一定张力，网络使用成为需要协商的议题，建议建立共同约定的屏幕时间规则。':'家庭沟通基本顺畅，网络使用尚未成为核心冲突点，可继续保持开放对话。')}</p>
     <ul class="highlight-list"><li>建议全家共同参与一次「屏幕时间家庭会议」，由孩子参与规则制定。</li><li>区分「监督」与「陪伴」：减少监控式语言，增加共同活动（做饭、运动、散步）。</li><li>关注父母自身的网络使用示范，家庭规则需统一、稳定、可执行。</li></ul>
     <span class="ch-tag ${familyAvg>=3.6?'tag-high':(familyAvg>=2.4?'tag-warn':'tag-ok')}">家庭系统优化建议：${familyAvg>=3.6?'从冲突管控转向关系修复':(familyAvg>=2.4?'建立共同屏幕规则':'维持开放沟通')}</span>`},
    {no:"六",title:"亲子关系画像",subtitle:"亲子互动质量、冲突模式、情感连接度",
     html:`<p class="report-note">提示：本量表未直接测量亲子关系，以下画像基于网络使用相关条目的间接信号推断。</p>
     <p>亲子情感连接度评估为：<b>${relationLevel}</b>。${relationLevel==='连接紧张'?'网络问题容易成为亲子冲突的导火索，孩子可能感受到被否定或不被理解，关系修复应优先于行为矫正。':(relationLevel==='连接松动'?'亲子之间仍有情感基础，但日常互动质量有待提升，建议增加非评价性共处时间。':'亲子之间保持较好的信任与连接，可在此基础上共同面对网络使用议题。')}</p>
     <ul class="highlight-list"><li>关系修复切入点：先处理情绪，再处理行为；先连接，后纠正。</li><li>每天安排 15 分钟「无屏幕亲子时间」，不谈学习和手机，只聊孩子感兴趣的话题。</li><li>避免将「上网」等同于「堕落」，把行为与孩子的人格分开评价。</li></ul>
     <span class="ch-tag ${relationLevel==='连接紧张'?'tag-high':(relationLevel==='连接松动'?'tag-warn':'tag-ok')}">关系修复切入点：${relationLevel==='连接紧张'?'情绪连接优先于行为管控':(relationLevel==='连接松动'?'增加非评价性共处时间':'维持信任共同协商')}</span>`},
    {no:"七",title:"青少年优势与资源盘点",subtitle:"性格优势、兴趣特长、支持系统梳理",
     html:`<p>测评不仅呈现风险信号，也反映受测者已具备的自我调节资源。以下是在作答中表现出的优势领域：</p>
     ${strengths.length?`<ul class="highlight-list">${strengths.map(s=>`<li>${s.replace(/。$/,'')}</li>`).join('')}</ul>`:`<p>本次作答中未发现显著低分条目，说明网络使用相关困扰分布较广，建议结合访谈进一步挖掘其兴趣、人际、学业等方面的积极资源。</p>`}
     <p style="margin-top:8px;"><b>支持系统建议：</b>列出 2-3 位受测者愿意倾诉的对象（家人、老师、朋友、教练等），明确在遇到诱惑或情绪困扰时可寻求的支持路径。</p>
     <span class="ch-tag tag-info">优势发展方向：把「能控制的时刻」扩展为「可控的日常节奏」</span>`},
    {no:"八",title:"综合评估结论",subtitle:"核心问题、成因分析、关键影响因素",
     html:`<p>综合 20 题测评结果，受测者当前网络使用筛查等级为 <b>${level.name}</b>（总分 ${total}/100）。</p>
     <p><b>核心问题：</b>${topDim.name}是当前最突出的信号，表现为${topDim.key==='dep'?'对网络使用的渴望与失控感明显':(topDim.key==='wd'?'离线时情绪与躯体反应较强烈':'网络使用已对现实功能造成明显影响')}。</p>
     <p><b>关键影响因素：</b>${level.name==='中重度问题'?'网络依赖、情绪调节困难、家庭沟通张力与现实成就感不足可能相互强化，形成恶性循环。':(level.name==='轻度问题'?'网络使用习惯尚未固化，主要受时间管理能力与现实活动吸引力不足影响，干预窗口期良好。':'网络使用处于健康范围，核心任务是维持现状并增强现实生活中的意义感与连接感。')}</p>
     <span class="ch-tag ${level.cls==='lv-high'?'tag-high':(level.cls==='lv-warn'?'tag-warn':'tag-ok')}">严重程度：${level.name}${level.name==='中重度问题'?'（需系统干预）':(level.name==='轻度问题'?'（需关注与引导）':'（健康范围）')}</span>`},
    {no:"九",title:"个性化干预方案建议",subtitle:"推荐营会班级 + 陪跑周期 + 重点关注领域",
     html:`<p>基于测评等级，给出以下分层干预建议（仅供参考，具体方案需结合面谈及家庭访谈）：</p>
     <div class="plan-grid"><div class="plan-card"><b>推荐营会班级</b><span>${campClass}</span></div><div class="plan-card"><b>建议陪跑周期</b><span>${campCycle}</span></div><div class="plan-card"><b>重点关注领域</b><span>${focusAreas}</span></div><div class="plan-card"><b>近期小目标</b><span>每周共同商定 1-2 个可执行的网络使用规则，并给予正向反馈。</span></div></div>
     <ul class="highlight-list" style="margin-top:12px;"><li>营会阶段：通过团体活动、户外体验、情绪管理工作坊重建现实连接与自我价值感。</li><li>陪跑阶段：以家庭为单位进行定期回访，协助家长调整沟通模式，巩固新习惯。</li><li>持续关注：每周记录屏幕使用时间、情绪波动事件与亲子冲突次数，动态调整方案。</li></ul>
     <span class="ch-tag tag-info">定制化干预路径：${campClass} + ${campCycle}</span>`},
    {no:"十",title:"预警与转介建议",subtitle:"如需医疗/精神科介入的转介指引与资源",
     html:`<p>${referral}</p>
     ${needReferral||mentalRisk==="高"?`<ul class="highlight-list"><li>优先预约当地三甲医院儿童青少年心理科 / 精神卫生中心门诊。</li><li>可联系中国心理学会注册系统、当地卫健委公布的心理援助热线获取转介信息。</li><li>若出现自伤、自杀意念或严重情绪崩溃，请立即前往急诊或拨打 120 / 心理危机干预热线。</li></ul><span class="ch-tag tag-high">预警：建议尽快进行专业评估</span>`:`<ul class="highlight-list"><li>保持现有支持系统，定期复评（建议 4-6 周后重测）。</li><li>如出现情绪持续低落、睡眠严重紊乱、学业明显下滑，再考虑转介。</li><li>心理援助热线可在情绪困扰时提供即时支持。</li></ul><span class="ch-tag tag-ok">预警：当前无需紧急转介</span>`}`}
  ];
  return chapters;
}

async function load(){
  const arr = await (await fetch('/api/results')).json();
  arr.sort((a,b)=> (b.id||0)-(a.id||0));
  document.getElementById('cnt').textContent = arr.length;
  const total = arr.length;
  const c = {正常水平:0,轻度问题:0,中重度问题:0};
  arr.forEach(r=>{ c[r.level]=(c[r.level]||0)+1; });
  document.getElementById('stats').innerHTML = `
    <div class="stat"><b>${total}</b><span>总测评人数</span></div>
    <div class="stat"><b style="color:var(--ok)">${c['正常水平']||0}</b><span>正常水平</span></div>
    <div class="stat"><b style="color:var(--warn)">${c['轻度问题']||0}</b><span>轻度问题</span></div>
    <div class="stat"><b style="color:var(--danger)">${c['中重度问题']||0}</b><span>中重度问题</span></div>`;
  if(!total){ document.getElementById('table-box').innerHTML='<div class="empty">暂无测评记录。请先在问卷页提交一份测评。</div>'; return; }
  let rows = arr.map(r=>{
    const i = r.info||{};
    return `<tr>
      <td>${r.id}</td>
      <td>${i.name||'—'}</td>
      <td>${(i.gender||'—')} / ${i.age?i.age+'岁':'—'}</td>
      <td>${i.grade||'—'}</td>
      <td><b style="color:var(--brand)">${r.total}</b></td>
      <td><span class="badge ${levelClass(r.level)}">${r.level}</span></td>
      <td>${fmtTime(r.submittedAt)}</td>
      <td><span class="row-btn" onclick="openReport(${r.id})">查看报告</span></td>
    </tr>`;
  }).join('');
  document.getElementById('table-box').innerHTML = `<table><thead><tr>
    <th>#</th><th>姓名</th><th>性别/年龄</th><th>年级</th><th>总分</th><th>等级</th><th>提交时间</th><th>操作</th>
  </tr></thead><tbody>${rows}</tbody></table>`;
}

async function openReport(id){
  const r = await (await fetch('/api/result/'+id)).json();
  const lv = LEVELS.find(l=>l.name===r.level) || {color:'#888',advice:'',cls:'lv-ok',name:r.level};
  const i = r.info||{};
  const R=58, C=2*Math.PI*R, frac=Math.max(0,Math.min(1,(r.total-20)/80)), arc=C*(1-frac);
  const dimsHtml = DIMENSIONS.map(d=>{
    const s = r.dims[d.key]||0; const pct=Math.round(s/d.full*100);
    return `<div class="dimrow"><span>${d.name}</span><span>得分 <b>${s}</b> / ${d.full}</span></div>
      <div class="dbar"><i style="width:${pct}%;background:${d.key==='impair'?'var(--gold)':'var(--brand-2)'}"></i></div>`;
  }).join('');

  const chapters = generateReportAdmin(r.dims, r.total, lv, i, r.answers||{});
  const chaptersHtml = chapters.map(ch=>`
    <div class="report-chapter">
      <div class="ch-head"><div class="ch-num">${ch.no}</div><div class="ch-title"><b>${ch.title}</b><span>${ch.subtitle}</span></div></div>
      <div class="ch-body">${ch.html}</div>
    </div>`).join('');

  const detail = DIMENSIONS.map(d=>{
    const qs = QUESTIONS.filter(q=>q[0]===d.key);
    const items = qs.map(q=>{
      const v = (r.answers&&r.answers[q[1]])||0;
      return `<div class="q"><span>Q${q[1]}. ${q[2]}</span><span><b style="color:var(--brand)">${v}</b> 分 · ${optLabel(v)}</span></div>`;
    }).join('');
    return `<h3 class="s">${d.name}</h3>${items}`;
  }).join('');

  document.getElementById('modal').innerHTML = `
    <span class="close" onclick="closeModal()">×</span>
    <div style="text-align:center;font-weight:800;font-size:17px;">测评报告 · ${i.name||'未填写'}</div>
    <div class="center" style="font-size:12.5px;color:var(--ink-2);margin-top:2px;">
      ${i.gender||'—'} · ${i.age?i.age+'岁':'—'} · ${i.grade||'—'} · ${i.date||''} · 施测人 ${i.by||'—'}
    </div>
    <div class="ring">
      <svg viewBox="0 0 140 140"><circle class="track" cx="70" cy="70" r="${R}"/>
        <circle class="arc" cx="70" cy="70" r="${R}" stroke="${lv.color}" stroke-dasharray="${C}" stroke-dashoffset="${arc}"/></svg>
      <div class="c"><b>${r.total}</b><small>总分 / 100</small></div>
    </div>
    <div class="center"><span class="badge ${levelClass(r.level)}">${r.level}</span></div>
    <h3 class="s">各维度分析</h3>${dimsHtml}
    <h3 class="s">十章综合报告</h3>${chaptersHtml}
    <h3 class="s">逐题明细</h3><div class="detail-list">${detail}</div>
    <div style="margin-top:16px;text-align:center;"><button class="btn ghost" onclick="exportOne(${id})">导出此报告文字</button></div>
  `;
  document.getElementById('mask').classList.add('show');
}
function closeModal(){ document.getElementById('mask').classList.remove('show'); }

function exportCSV(){
  fetch('/api/results').then(r=>r.json()).then(arr=>{
    const header = ['序号','姓名','性别','年龄','年级','施测日期','施测人','网络依赖','戒断反应','功能损害','总分','等级','提交时间'];
    const lines = arr.map(r=>{const i=r.info||{};return [r.id,i.name||'',i.gender||'',i.age||'',i.grade||'',i.date||'',i.by||'',r.dims.dep||0,r.dims.wd||0,r.dims.impair||0,r.total,r.level,fmtTime(r.submittedAt)];});
    const csv = [header,...lines].map(row=>row.map(c=>'"'+(''+c).replace(/"/g,'""')+'"').join(',')).join('\n');
    const blob = new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8'});
    const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='测评记录.csv'; a.click();
  });
}

async function exportOne(id){
  const r = await (await fetch('/api/result/'+id)).json();
  const i=r.info||{}; const lv=LEVELS.find(l=>l.name===r.level)||{advice:''};
  const dims = DIMENSIONS.map(d=>`${d.name}：${r.dims[d.key]||0} / ${d.full}`).join('\n');
  const chapters = generateReportAdmin(r.dims, r.total, lv, i, r.answers||{});
  const reportText = chapters.map(ch=>`${ch.no}、${ch.title}\n${ch.html.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim()}`).join('\n\n');
  const txt = `【测评报告】${i.name||'未填写'}\n性别 ${i.gender||'-'} 年龄 ${i.age||'-'} 年级 ${i.grade||'-'}\n施测日期 ${i.date||'-'} 施测人 ${i.by||'-'}\n\n各维度：\n${dims}\n\n总分 ${r.total} / 100  等级：${r.level}\n\n十章综合报告：\n${reportText}\n\n注：本结果由自研筛查工具生成，仅供参考，不构成临床诊断依据。`;
  navigator.clipboard.writeText(txt).then(()=>alert('报告文字已复制到剪贴板'));
}

load();
</script>
</body>
</html>
'''

out = TEMPLATE.replace('__CONSTS__', consts)
open('admin.html', 'w', encoding='utf-8').write(out)
print('admin.html 已生成，大小', len(out), '字节')
