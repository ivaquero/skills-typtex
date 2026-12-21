# typst-tex-skills

English | [简体中文](README.zh.md)

A collection of Agent Skills for modeling and typesetting with Typst and LaTeX.

Each skill is a self-contained package: a `SKILL.md` loaded on demand, plus `scripts/` (deterministic code), `references/` (long-form documents, read on demand), and `assets/` (templates and fixtures, never loaded into context). The `name` in the `SKILL.md` frontmatter must equal the directory name; otherwise the skill will not be loaded.

## Contents

| Group     | Skill                       | Summary                                                        |
| :-------- | :-------------------------- | :------------------------------------------------------------- |
| Reference | [`tex-doc`](#tex-doc)       | LaTeX math: environments, delimiters, notation                 |
| Reference | [`typ-book`](#typ-book)     | Typst general: assets, long lines, typstyle                    |
| Reference | [`typ-slide`](#typ-slide)   | touying slides: skeleton, columns, glyphs, review              |
| Tool      | [`typ2drawio`](#typ2drawio) | Batch-generate draw.io mind maps from Typst handouts           |
| Tool      | [`typ2marimo`](#typ2marimo) | Convert Typst chapters to marimo notebooks with layered checks |
| Tool      | [`tex2typ`](#tex2typ)       | Replicate LaTeX layout in Typst: compile → measure → calibrate |

## Installing a skill

Place the package in a directory scanned by WorkBuddy and it takes effect:

```bash
cp -r <skill> ~/.workbuddy/skills/<skill>            # user-level, available in all projects
cp -r <skill> <project>/.workbuddy/skills/<skill>    # project-level, available in that repository only
```

### Install with npx

```bash
npx skills add <owner>/<repo>@<skill-name> -g -y
```

Hard constraints and shared conventions of packages such as `typ2drawio` (the directory name, the `SKILL.md` `name`, and the registration name must be identical) are documented in each package's `SKILL.md`.

## Package details

### tex-doc

Style rules for writing LaTeX math. Apply them when writing, editing, or reviewing formulas — covering inline and display math, multi-line derivations, matrices and determinants, systems of equations and piecewise functions, delimiter sizing, transpose / limit / argmin notation, and roman, bold, and italic font commands. After writing, re-check with `scripts/check_style.py`; `--selfcheck` cross-checks the script's rule table against the rule table in `SKILL.md` in both directions.

### typ-book

General rules for writing and editing Typst handouts and books: where to store code, image, and data assets and how to include them via `read()`, `image()`, and `csv()`; special-character glyphs; keeping long sentences unsplit; phonokit phonetic charts; typstyle formatting; and differences from qooklet for book manuscripts. For slide (deck) rules, use `typ-slide` instead.

### typ-slide

Rules for writing and editing touying-quick slides: identify the form → copy the skeleton → split columns → glyphs and dense tables → compile and review; covers touying-quick and theorion exported symbols, per-page capacity, and full-page figure review. General asset rules and book typesetting are covered in `typ-book`.

### typ2drawio

Batch-generate editable draw.io `.drawio` mind maps from a set of Typst handout files `vNN*.typ` using a four-way radial concept-map layout, with file names aligned to the numbering in the lesson-plan docx; includes structure, numbering, noise, and overlap checks plus previews.

### typ2marimo

Convert Typst chapter files `.typ` into marimo notebooks `.py`, supporting multi-chapter merging, migration of formulas, definitions, figures, and code blocks, variable-conflict fixes, and adaptation to marimo-book publishing.

### tex2typ

Faithfully replicate a LaTeX document (`.tex` / `.cls` / `.sty`, with a reference PDF) in Typst (`.typ`): compile → extract PDF layout using the standard library only → span-by-span comparison → linear correction of constants; includes templating, adaptive checks, and convergence to numerical precision.

## Design

Every package follows five shared conventions:

1. **Self-contained packages.** A skill is a directory that can be copied anywhere and still works: `SKILL.md` is the entry point, `scripts/` holds deterministic code, `references/` holds long-form documents, and `assets/` holds fixtures. The directory name, the `name` in `SKILL.md` frontmatter, and the registration name must be identical.
2. **Progressive disclosure.** Only `SKILL.md` is loaded when a skill triggers. `references/` is read on demand, one file at a time; `assets/` never enters the context and exists solely as input to self-checks. `SKILL.md` stays within a soft budget of 5000 tokens / 500 lines.
3. **Deterministic scripts, standard library only.** Generation, measurement, and verification are Python scripts with no third-party dependencies, runnable offline. The agent handles judgment; scripts handle everything that must be repeatable.
4. **Explicit completion criteria.** Every workflow step ends with a checkable criterion (exit code 0, zero overlaps, matching counts), and each package lists known pitfalls and degradation paths for missing tools.
5. **Verification of both artifacts and documentation.** Every package ships a self-check entry (`selfcheck.py`, or `check_style.py --selfcheck` for `tex-doc`) that cross-checks code against the rule tables in `SKILL.md`, runs fixture round-trips, and keeps external rule files in sync. `tools/verify_all.py` discovers packages by scanning for `SKILL.md` and layers lint, size, line-ending, and table gates on top.

```mermaid
flowchart TB
    subgraph PKG["Skill package (self-contained directory)"]
        SKILL["SKILL.md<br/>entry: rules, steps, completion criteria, pitfalls"]
        REF["references/*.md<br/>long-form docs, read on demand"]
        SCR["scripts/*.py<br/>deterministic code, stdlib only, offline"]
        AST["assets/<br/>fixtures for self-checks"]
    end
    AGENT["Agent context<br/>loads SKILL.md on trigger"] -.->|"reads on demand"| REF
    AGENT -->|"runs"| SCR
    SCR -->|"reads"| AST
    SCR -->|"verifies"| OUT["Deliverables<br/>.typ · .tex · .drawio · .py"]
    AGENT -->|"applies rules and steps"| OUT
    CHECK["selfcheck / verify_all.py"] -->|"doc ↔ code consistency"| PKG
```

Skill types and the generic workflow loop:

| Type                       | Packages                                           | Governs                                        |
| :------------------------- | :------------------------------------------------- | :--------------------------------------------- |
| Hybrid (rules + procedure) | `tex-doc`, `typ-book`                              | Hard rule tables plus an ordered procedure     |
| Workflow                   | `typ-slide`, `typ2drawio`, `typ2marimo`, `tex2typ` | Fixed steps from input to verified deliverable |

```mermaid
flowchart LR
    IN["Input<br/>classify form, confirm criteria"] --> GEN["Generate<br/>scripts or rules"]
    GEN --> VER["Verify<br/>scripts + self-check, exit code 0"]
    VER -->|"findings"| FIX["Fix<br/>follow pitfalls"]
    FIX --> VER
    VER -->|"clean"| OUT["Deliver<br/>artifacts + preview / report"]
```

## Gates

This repository ships its own standalone gates (with no dependency on other repositories):

```bash
python tools/verify_all.py        # package self-checks + ruff + ty + size threshold + rumdl + EOL + tables, summary at the end
python tools/tokencheck.py --top  # 5000-token / 500-line soft threshold
python tools/eolcheck.py          # line-ending consistency
python tools/tablecheck.py <md path>  # table column alignment
```

After editing `.md` files, also run `rumdl check` and `rumdl fmt --check`; after editing tables, run `python tools/tablefix.py --write <path>` first, then re-check.
