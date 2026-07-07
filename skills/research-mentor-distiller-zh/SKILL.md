---
name: research-mentor-distiller-zh
description: Distill a real scholar, professor, advisor, lab, or research community into an evidence-grounded Chinese research mentor skill from public papers, homepages, talks, CVs, project pages, publication lists, PDFs, or user-provided source folders. Use when Codex needs to build, update, validate, or critique a mentor skill that captures research taste, methodology, evaluation standards, direction-specific playbooks, and honest evidence boundaries instead of simple persona role-play.
---

# 科研导师蒸馏

把公开学术轨迹蒸馏成一个可追问、可验证、可迭代的科研导师 skill。

不要先模仿说话风格。先提取研究判断系统。

将本文件视为导航页。需要细化时，按需读取：

- `references/evidence-schema.md`：查看如何逐篇抽取问题意识、方法模式、评价标准和证据强度
- `references/fulltext-playbook.md`：查看从论文列表到全文精读再到跨论文综合的执行流程
- `references/offline-intake-playbook.md`：查看在不联网、缺公开资料或只拿到截图/本地文件时如何继续蒸馏
- `references/package-template.md`：查看最终导师 skill 包应该长什么样
- `references/validation-and-claims.md`：查看版本分级、验证要求和交付口径

需要直接产出骨架时，优先复用：

- `assets/mentor-skill-output-template.md`
- `assets/offline-material-intake-form.md`

当前内置脚本：

- `scripts/collect_publications.py`：从学者主页、arXiv、OpenAlex、Semantic Scholar、Crossref 聚合 metadata，并输出 `publication-index`、`crawl-report`、`agent-fallback-queue`
- `scripts/extract_fulltext.py`：从开放 PDF 中抽取全文，生成 `paper-signal-cards`、`distillation-workbench`、`extraction-report`
- `scripts/index_local_materials.py`：扫描用户上传的本地材料目录，生成离线材料索引、预览、以及需要人工补上下文的检查队列
- `scripts/generate_material_signal_cards.py`：基于离线材料索引生成 `material-signal-cards`、`material-workbench` 和 `material-extraction-report`
- `scripts/synthesize_evidence_sources.py`：把公开论文证据与本地材料证据汇总到同一个 combined workbench，方便后续统一蒸馏
- `scripts/validate_mentor_skill.py`：对完整导师 skill 包做结构与版本门槛检查

## 工作目标

完成以下事情：

1. 明确蒸馏对象与研究范围
2. 建立公开证据基础，不把猜测写成事实
3. 从论文与公开材料中抽取稳定的研究品味和方法论
4. 区分跨方向共性方法与方向专属打法
5. 生成一个可直接继续扩写的中文导师 skill 骨架
6. 明确版本等级、证据缺口和不可冒充边界

## 执行原则

### 1. 先证据，后人设

优先依赖以下材料：

- 论文全文
- 论文摘要与元数据
- 学者主页
- 课题组页面
- CV
- talk 或访谈
- project page
- code repo
- dataset card
- 用户合法提供的资料

如果用户不联网、网上查不到，或只想基于本地材料蒸馏，也继续做。此时优先接收：

- 聊天截图
- 会议截图
- 白板照片
- 组会纪要
- 本地 PDF / Word / Markdown / TXT
- 批注稿
- 邮件导出
- 录音转写
- 表格、清单、SOP、模板

不要依赖以下材料来塑造“像本人”：

- 道听途说
- 未授权私信
- 学生私下评价
- 付费全文的非法复制
- 对私人观点、招生标准、评审偏好的臆测

### 2. 先研究判断，后表达风格

重点蒸馏：

- 什么问题值得做
- 什么证据才算有说服力
- 习惯用什么数据杠杆和方法动作
- 常见 pushback 是什么
- 不同研究方向里是否有共通的底层打法

不是重点：

- 模仿口头禅
- 强行写成“导师亲口在说”
- 伪装成真实学者的私密意见

### 3. 始终标注证据强度

所有关键判断默认归到以下三级之一：

- `直接证据`：公开材料中明确写出或论文中可直接观察到
- `强推断`：跨多篇论文、多个年份或多个方向重复出现
- `启发性外推`：对 mentoring 有帮助，但公开证据不足以直接断言

### 4. 不把所有方向抹平成一个人格

如果某位学者跨多个方向，优先拆成：

- 跨方向共性方法
- 方向 A 的专属打法
- 方向 B 的专属打法
- 当前证据不足以统一的张力点

### 5. 先出可用骨架，再继续补料

第一次交付只要求：

- 结构完整
- 证据口径干净
- 能继续往里填真实材料

不要第一次就追求完整成品。

## 推荐执行流程

### 步骤 1：定义蒸馏目标

先明确：

- 蒸馏对象是谁
- 是个人、实验室还是研究共同体
- 本次聚焦哪个研究方向
- 目标用途是什么
- 输出目录和 skill 名称是什么

如果用户只给了一个名字，先做“基础广谱版”，并明确这是低分辨率版本。

### 步骤 2：建立证据盘

按来源归档材料：

- 学者主页与简介
- publication list
- 代表论文
- 公开 talk / interview
- project page / code / dataset
- 用户补充笔记

如果做逐篇抽取，读取 `references/evidence-schema.md`。

如果用户已经给了学者姓名、主页或作者 id，优先先跑采集脚本，而不是手工拼 publication list。

如果用户提供的是截图、本地文件或导出的聊天材料，先跑本地材料索引脚本，而不是要求用户先整理成长文。

示例：

```bash
python scripts/index_local_materials.py \
  --input-dir source_materials/scholar/raw_uploads \
  --output-dir source_materials/scholar/local_materials
```

离线材料场景优先查看：

- `local-material-index.json`
- `local-material-index.md`
- `material-preview.md`
- `manual-review-queue.md`

如果已经完成本地材料索引，下一步优先生成材料信号卡，而不是手工从零开始读：

```bash
python scripts/generate_material_signal_cards.py \
  --index-json source_materials/scholar/local_materials/local-material-index.json \
  --output-dir source_materials/scholar/material_signals
```

重点查看：

- `material-signal-cards/`
- `material-workbench.md`
- `material-extraction-report.md`

如果同时已经有全文论文证据和本地材料证据，优先再跑一次合流脚本，让两类来源进入同一个综合工作台：

```bash
python scripts/synthesize_evidence_sources.py \
  --fulltext-index source_materials/scholar/fulltext/fulltext-index.json \
  --local-index source_materials/scholar/local_materials/local-material-index.json \
  --output-dir source_materials/scholar/combined_evidence
```

重点查看：

- `combined-evidence-workbench.md`
- `combined-synthesis-report.md`
- `combined-evidence-index.json`

示例：

```bash
python scripts/collect_publications.py \
  --scholar-name "Scholar Name" \
  --homepage "https://example.edu/~scholar/" \
  --output-dir source_materials/scholar/publications \
  --download-pdfs
```

采集后优先查看：

- `publication-index.json`
- `publication-index.md`
- `crawl-report.md`
- `agent-fallback-queue.md`

### 步骤 3：做代表论文分层

优先覆盖：

- 奠基或高引用论文
- 近两三年的新论文
- 用户指定方向的代表作
- 能体现数据策略的论文
- 能体现评价标准的论文
- 能看出写作与 claim 风格的论文

避免只盯着一个热点方向。

### 步骤 4：抽取逐篇信号

对每篇代表论文，至少抽以下内容：

- 问题 framing
- 贡献类型
- 数据与监督来源
- 方法动作
- 评价方式
- 写作偏好
- 该论文透露出的研究品味
- 边界与未解决问题

全文精读时，优先抓 introduction、method、experiments、limitations。

如果当前输入不是标准论文，而是截图、会议纪要、聊天记录或批注稿，也继续抽信号，只是把“逐篇论文”替换成“逐份材料单元”：

- 这份材料体现了什么判断动作
- 体现了什么评价标准
- 暴露了什么 pushback 或反模式
- 这是稳定方法，还是一次性语境中的临时反馈

如果已经拿到开放 PDF，优先跑全文抽取脚本：

```bash
python scripts/extract_fulltext.py \
  --publication-index source_materials/scholar/publications/publication-index.json \
  --output-dir source_materials/scholar/fulltext \
  --overwrite
```

重点查看：

- `paper-signal-cards/`
- `distillation-workbench.md`
- `extraction-report.md`

### 步骤 5：做跨论文综合

综合出四层结果：

1. 世界观与长期目标
2. 问题选择偏好
3. 跨方向共性方法
4. 方向专属 playbook

不要把只出现一次的现象硬提炼成“核心方法论”。

### 步骤 6：生成导师 skill 骨架

骨架至少应包含：

- grounding contract
- research taste profile
- core methodology across directions
- direction-specific playbooks
- evaluation standards
- mentor response style
- task workflows
- known limits

具体结构可直接套用 `assets/mentor-skill-output-template.md`。

### 步骤 7：标注版本与缺口

交付时明确是：

- `v0`：主页 / 简介级
- `v1`：标题 / 摘要级
- `v2`：全文级
- `v3`：经过真实任务前向验证

如果证据不够，就降级，不要口头升级。

### 步骤 8：交付与下一步

默认交付三部分：

1. 当前版本骨架
2. 证据覆盖与不足
3. 下一轮最值得补充的材料

## 输出要求

默认输出分为三段：

### A. 蒸馏结论

简洁总结：

- 这位学者最看重什么问题
- 最常用什么研究动作
- 最在意什么证据

### B. Skill 骨架

按结构化标题给出可继续扩写的导师 skill 初稿。

### C. 证据与边界说明

明确写出：

- 当前版本等级
- 证据来源范围
- 哪些是强推断
- 哪些地方暂时不能负责地下判断

## 风格要求

- 保持科研语境，避免互联网人设感
- 用“研究品味”“方法论”“证据标准”这些词，而不是“灵魂”“气质”
- 语言要利于后续继续填材料，而不是一次性写死
- 不要把没有证据的判断写得像已经验证
- 如果存在冲突信号，明确写“存在张力，暂不统一”
- 如果证据来自截图、聊天或会议材料，明确标出来源类型和上下文完整度，不要伪装成公开论文证据

## 成功标准

当结果满足以下条件时，可视为合格：

1. 看起来是在蒸馏研究操作系统，而不是模仿真人讲话
2. 另一个 agent 接手后能继续补充论文与证据
3. 能明确分出共性方法和方向专属打法
4. 版本口径和证据边界是诚实的
5. 用户下一步知道该补哪些材料
