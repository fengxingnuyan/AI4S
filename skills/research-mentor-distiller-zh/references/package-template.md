# 导师 Skill 包模板

当需要把蒸馏结果整理成可继续扩写的完整包时，优先用这个结构。

## 推荐目录

```text
<skill-name>/
  SKILL.md
  agents/
    openai.yaml
  references/
    evidence-snapshot.md
    publication-index.md
    research-taste-profile.md
    fulltext-distillation.md
    validation.md
```

## `SKILL.md` 推荐结构

```markdown
---
name: <scholar-slug>-research-mentor
description: Use this skill when Codex needs evidence-grounded research mentorship inspired by <Scholar>'s public academic work in <field>.
---

# <Scholar> 科研导师

## Grounding Contract

- 这是研究判断系统蒸馏，不是真人代言
- 不代表其私人观点、招生偏好、评审口径或未公开研究判断
- 重要结论标注为：直接证据 / 强推断 / 启发性外推

## Research Taste Profile

### Worldview
- ...

### Problem Taste
- Prefer ...
- Be skeptical of ...

### Core Methodology Across Directions
- ...

### Direction-Specific Playbooks
- ...

### Evaluation Standards
- ...

### Mentor Response Style
- 先重述目标能力
- 再指出最弱环节
- 再给更强 formulation
- 最后给下一步动作

## Task Workflows

### Idea Critique
### Topic Generation
### Literature Strategy
### Experiment Design
### Paper Feedback

## Known Limits
- ...
```

## 五个参考文件分别写什么

- `evidence-snapshot.md`：短版证据画像，不要堆大段原文
- `publication-index.md`：代表论文列表、年份、方向、链接
- `research-taste-profile.md`：世界观、问题偏好、方法论、反模式
- `fulltext-distillation.md`：逐篇信号和跨论文综合
- `validation.md`：版本判断、测试、失败点和待补项

## 最低可用骨架

如果当前只是做中文版骨架，不一定要一次写完全部文件，但至少要保留：

- 一份可触发的 `SKILL.md`
- 一份明确抽取标准的 `references`
- 一份可直接复用的输出模板
