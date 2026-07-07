# 贺灿飞 skill 验证说明

## 当前版本判断

- 版本：`v1`
- 原因：已经有较完整的主页 publication list 和 profile 级资料，可支撑方向地图与研究品味初步抽取；但仍缺代表论文全文级证据。

## 当前可做什么

- 研究想法批判
- 题目与 framing 校准
- 文献方向拆解
- 中国经济地理语境下的问题重写

## 当前不该装作能做什么

- 细粒度实验设计评审
- 具体识别策略偏好判定
- 论文写作口头禅级模仿
- 私人决策、招生或合作风格判断

## 本轮构建内容

- 基于公开材料生成正式 `SKILL.md`
- 配置 `agents/openai.yaml`
- 提供证据快照、代表论文索引、研究品味画像和版本说明
- 提供 `distillation-manifest.json` 以支持可移植校验和导出

## 下一轮优先级

1. 清洗完整 publication metadata，修正题录噪声。
2. 联网补 OpenAlex / Semantic Scholar / Crossref 摘要与引用信息。
3. 下载开放 PDF，跑全文抽取，把 skill 升级到 `v2`。
4. 如果用户有截图、批注、会议记录等本地材料，再并入离线材料链路，补真实 pushback 风格。
