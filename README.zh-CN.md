# FirstHint｜苗头

**AI 市场情报与机会发现 Skill**

> 在趋势形成之前，看见机会的苗头。

[English](README.md) · [简报示例](docs/examples/host-research.md) · [研究案例](docs/README.md) · [Skill 工作方式](SKILL.md)

FirstHint 围绕你提出的问题，跨平台、跨语言查找市场变化、用户亲历和竞品动态。每项重要发现都附原始出处和日期，并指出反例与证据缺口。想探索商业机会时，可以继续追问哪些假设值得验证、什么结果会推翻它。

面向创业者、产品经理、产品营销经理、GTM 团队、咨询顾问和商业研究人员。默认按需研究最近 30 天，也可以指定日期、地区、语言或平台。

原名 Vantage。新安装使用 `$firsthint`。已有用户更新后请将 Skill 目录改为 `firsthint`，如使用虚拟环境请重新创建并安装。旧版 `vantage` 命令和 `sourceglint` Python 包继续可用。

> $firsthint 日本用户用 AI 会议助手做完纪要后，还会手动核对哪些内容？查最近 60 天的日文原帖，也找找几乎不用返工的例子。

### 从用户原文到研究发现

**上传零报错，为什么一个相册从 620 张变成了 493 张？** 从 Google Photos 迁往 Immich 的用户发现，部分照片已经上传，却没进对应相册。团队该重写导入器，还是先帮用户查清差异？[看原帖、后续更正和与直接问 Codex 的同题对照](docs/examples/host-research.md)。

在[日本市场研究](docs/examples/beta-final-2026-11-24/demand.md)中，一位作者会回听录音或对照资料，检查工具对数字的解读。另一位作者说，部门内部纪要几乎不需要手改。两种体验可以同时成立。**用户会在哪些细节上回听原音？** 这值得继续追问。已保留的四条记录还不足以判断这种需求有多普遍。

日本案例根据 2026 年 11 月 Beta 研究记录整理。[数字核对原文](https://note.com/m_aicreator04/n/n7eedb95d2d05) · [较少返工的反例](https://note.com/shikigami_hr/n/n3ad70648994c)

| 还可以问什么 | 研究重点 |
| --- | --- |
| [行业研究](docs/examples/beta-final-2026-11-24/industry.md) · 编程智能体最近有哪些变化？ | 区分功能预览、正式发布和真实采用。 |
| [竞争情报](docs/examples/beta-final-2026-11-24/competition.md) · Cursor 与 Copilot 分别更新了什么？ | 对齐维度，标出哪一方缺少一手反馈。 |
| [机会发现](docs/examples/beta-final-2026-11-24/opportunity.md) · API 没返回行动项，值得做产品吗？ | 先排查现有配置能否解决，再看有没有独立用户需求。 |

## 开始使用

**1. 首次安装，在终端运行一行命令。** 已安装可跳过。

```sh
git clone --depth 1 https://github.com/NextVariable/FirstHint.git ~/.codex/skills/firsthint
```

**2. 打开 Codex 新对话，粘贴下面这句话。** 可以把问题换成自己的。日常调研用 Codex 自带的网页搜索和阅读能力，无需部署服务器、安装 Python 或申请额外的 API Key。

```text
$firsthint 最近 30 天，AI 视频创作者在哪些环节反复返工？找出用户原帖、替代做法和反例。
```

- **核对材料**　给出原文和截止时间，检查更正、重复披露、独立事件和数据口径。要求只看所给材料时，不扩大检索范围。
- **跨平台调研**　按问题和当地语言选择来源，先回答，再列日期、原始链接、反例与证据缺口。默认按发现组织，按需分平台对照。
- **探索机会**　明确要求后，才进一步梳理用户、痛点、替代做法、验证方法和推翻条件。产品或 GTM 建议也需单独提出。

## 按需使用连接器与证据导出

需要指定连接器、全新 JSONL 证据账本或单独核验引文时，可以直接提出。特定连接器能补足关键缺口时，Skill 也可按需使用。[交互流程](references/host-protocol.md)需要 Python 3.10+、交互式终端与能处理结构化请求的智能体。

```sh
cd ~/.codex/skills/firsthint
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/firsthint doctor
```

Windows 使用 `.venv\Scripts\python.exe` 和 `.venv\Scripts\firsthint.exe`。doctor 只检查本地准备情况。[混合配置](config/sources-hybrid.yaml)包含 GitHub、Reddit、Hacker News、YouTube、Qiita 和宿主网页搜索。实际覆盖受权限、限流、语言和样本影响，以当次访问记录为准。

需要更广的连接器检索时，可在交互流程中使用[扩展配置](config/sources-expanded.yaml)和 `--public-sources-only`。它从 45 个公开连接器候选和宿主搜索中按题选源，沿用原有查询预算。部分渠道需要公司招聘板、应用 ID 或本地工具，详见[调用方法与限制](references/host-protocol.md)。计费接口默认零次。见[与 last30days 的对照](docs/last30days-5.md)。

`firsthint` 命令默认自适应检索，最多三轮。旧 `sourceglint` 命令和 Python API 保留单轮默认值。见[调用示例](docs/examples/vantage-1.0.md)。以下状态只适用于完整流程。宿主直接研究不会自动生成账本或获得独立语义校验标记。

<details>
<summary>如何解读完整流程的状态和可信度</summary>


- `status`：`SUCCESS` 表示必要执行阶段已完成且有可用简报；`PARTIAL` 表示有可用输出但有阶段降级；`NO_EVIDENCE` 表示没有可用证据；`FAILED` 表示执行失败。`SUCCESS` 不等于覆盖完整或质量合格。
- `delivery_level`：`full_brief`、`evidence_backed_brief`、`evidence_only_report` 或 `no_evidence`，表示交付层级，不替代 `status`。
- `research_quality`：独立的覆盖规则结论（`ADEQUATE`、`LIMITED` 或 `NOT_ASSESSED`），不能由简报成功反推。
- JSON 同时提供 `execution_status` 和兼容字段 `status`。每条事实性发现附带证据支持状态：`supported`（引文可在所引来源中逐字定位）、`verified`（另经宿主语义支持校验）、`partial`（只能支持部分陈述）、`vendor_only`（仅有厂商材料支持）或 `unverified`（无法确认）。合法但无关的引用、拼接引文和厂商自称的“独立测试”都会被拒绝，不会被标为已验证事实。
- 行业、需求与竞争研究是基础能力；机会发现和产品建议只在明确请求时生成。

</details>

## 版本和文档

当前 Skill 使用 `main`。复现 [v1.0.0b1](https://github.com/NextVariable/FirstHint/tree/v1.0.0b1) 时，把安装命令改成 `--branch v1.0.0b1` 并使用另一个空目录。Python 包版本无法区分 Skill 的每次修订，复测时请用 `git rev-parse HEAD` 记录提交。

[文档与历史档案](docs/README.md) · [参与开发](CONTRIBUTING.md) · [MIT 许可](LICENSE)
