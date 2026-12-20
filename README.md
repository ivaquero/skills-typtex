# typst-tex-skills

Typst / LaTeX 相关的一组建模与排版 Agent Skill，自 [skills](https://github.com/ivaquero/skills) 仓库按主题剥离而来（2026-12-21）。

每个 skill 都是自包含的包：一份按需加载的 `SKILL.md`，外加 `scripts/`（确定性代码）、`references/`（长文档，按需读取）和 `assets/`（模板与夹具，永不进入上下文）。`SKILL.md` frontmatter 里的 `name` 必须等于目录名，否则不会被加载。

## 目录

| 分组     | Skill                       | 一句话                                  |
| :------- | :-------------------------- | :-------------------------------------- |
| 项目规范 | [`tex-doc`](#tex-doc)       | LaTeX 数学公式：环境、括号、记号        |
| 项目规范 | [`typ-book`](#typ-book)     | Typst 通用：资源、长句、typstyle        |
| 项目规范 | [`typ-slide`](#typ-slide)   | touying 幻灯片：骨架、分栏、字形、复核  |
| 工具     | [`typ2drawio`](#typ2drawio) | Typst 讲义批量生成 draw.io 思维导图     |
| 工具     | [`typ2marimo`](#typ2marimo) | Typst 章节转 marimo notebook 并逐层校验 |
| 工具     | [`tex2typ`](#tex2typ)       | LaTeX 版式复刻为 Typst，编译→测量→校准  |

## 安装 skill

把包放到 WorkBuddy 会扫描的目录即可生效：

```bash
cp -r <skill> ~/.workbuddy/skills/<skill>            # 用户级，所有项目可用
cp -r <skill> <project>/.workbuddy/skills/<skill>    # 项目级，仅该仓库可用
```

### 用 npx 安装

```bash
npx skills add <owner>/<repo>@<skill-name> -g -y
```

`typ2drawio` 等包的硬约束与公共约定（目录名、`SKILL.md` 的 `name`、接入名三者一致）见各包 `SKILL.md`。

## 包说明

### tex-doc

LaTeX 数学公式的写法规范。写、改、审查公式时套用——覆盖行内与独立公式、多行推导、矩阵与行列式、方程组与分段函数、括号尺寸、转置/极限/argmin 记号、正体粗体斜体字体命令；落笔后用 `scripts/check_style.py` 复查；`--selfcheck` 会把脚本规则表与 `SKILL.md` 的规则表双向核对。

### typ-book

编写与修改 Typst 讲义与书稿的通用规则：代码 / 图片 / 数据三类外部文件的存放位置与 `read()` / `image()` / `csv()` 引入方式，特殊字符字形，长句不切分，phonokit 语音图表，typstyle 格式化与书稿 qooklet 差异。幻灯片（deck）规则改用 `typ-slide`。

### typ-slide

编写与修改 touying-quick 幻灯片的规则：形态判定 → 骨架照抄 → 分栏 → 字形 / 密表 → 编译复核；含 touying-quick 与 theorion 导出符号、单页容量与整页图复核。通用资源规则与书稿排版见 `typ-book`。

### typ2drawio

把一批 Typst 讲义 `vNN*.typ` 按四向放射式概念图版式批量生成为可编辑的 draw.io `.drawio` 思维导图，并按教案 docx 编号对齐文件名；含结构、编号、噪声、重叠校验与预览。

### typ2marimo

把 Typst 章节文件 `.typ` 转换成 marimo notebook `.py`，支持多章整合、公式 / 定义 / 插图 / 代码块迁移、变量冲突修复，并适配 marimo-book 成书。

### tex2typ

把 LaTeX 版式文档（`.tex` / `.cls` / `.sty`，附参考 PDF）严格复刻成 Typst（`.typ`）：编译 → 纯标准库提取 PDF 版面 → 逐 span 比对 → 线性修正常量；含模板化、自适应检验与数值精度收敛。

## 门禁

本仓库自带独立门禁（不依赖其他仓库）：

```bash
python tools/verify_all.py        # 包自检 + ruff + ty + 篇幅门槛 + rumdl + 行尾 + 表格，末尾汇总
python tools/tokencheck.py --top  # 5000 token / 500 行软门槛
python tools/eolcheck.py          # 行尾一致性
python tools/tablecheck.py <md 路径>  # 表格列宽对齐
```

改动 `.md` 后同时跑 `rumdl check` 与 `rumdl fmt --check`；改动表格后先 `python tools/tablefix.py --write <路径>` 再复检。
