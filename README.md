# Skills Repository

This repository contains custom skills for Claude Code.

## Available Skills

### Citation Checker

自动检测论文引用是否真实存在，验证 DOI、标题、作者、会议/期刊等信息是否匹配。

**功能特点:**
- 支持有 DOI 和无 DOI 两种验证场景
- 通过 Crossref API、DBLP、Google Scholar 等多个数据源验证
- 检测虚假引用、信息错误、张冠李戴等问题
- 批量验证参考文献列表

**使用方法:**

在 Claude Code 对话中，当提供论文引用、参考文献列表或 DOI 时会自动应用此技能。

```
/check 引用这篇论文是否真实存在：[引用信息]
```

或直接提供引用：
```
帮我验证这个参考文献：10.1145/3774904.3792807
```

**验证流程:**

1. **有 DOI 的论文**
   - DOI 格式检查
   - Crossref API 验证
   - DOI.org 重定向验证

2. **无 DOI 的论文**
   - Crossref API 标题/作者搜索
   - DBLP 计算机文献搜索
   - Google Scholar 搜索
   - Semantic Scholar API
   - 出版商官网验证

**目录结构:**

```
skills/
├── citation-checker/
│   ├── SKILL.md              # Skill 定义文件
│   ├── README.md             # 使用说明
│   └── citation_checker.py   # Python 验证工具
└── README.md                 # 本文件
```

## 添加新 Skill

1. 在 `skills/` 目录下创建新的 skill 文件夹
2. 添加 `SKILL.md` 文件（包含 YAML frontmatter）
3. 添加相关的代码文件和文档

### SKILL.md 格式

```yaml
---
name: skill-name
description: Short description
user-invocable: true/false
allowed-tools: Tool1, Tool2, ...
---

# Skill 详细说明
```

## License

MIT
