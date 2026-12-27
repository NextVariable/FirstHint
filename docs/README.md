# FirstHint｜苗头 · 文档 · Documentation

[中文入门](../README.zh-CN.md) · [English](../README.md) · [Skill](../SKILL.md) · [变更记录 / Changelog](../CHANGELOG.md)

## 从问题开始 · Start with a question

| 想了解什么 / Question | 记录 / Example | 适用边界 / Scope |
| --- | --- | --- |
| 照片迁移、云端代码审查与市场简报 | [三份简报 / Host research](examples/host-research.md) | 跨平台用户反馈、厂商公告对照、模拟核查题 |
| 用户为何还会回听原音？ | [日文用户反馈 / User needs](examples/beta-final-2026-11-24/demand.md) | 四条历史样本，包含反例 |
| 新发布能否证明采用增长？ | [行业变化 / Industry](examples/beta-final-2026-11-24/industry.md) | 厂商更新只支持其披露的能力 |
| 两家产品可以比较到哪一步？ | [Cursor 与 Copilot / Competition](examples/beta-final-2026-11-24/competition.md) | 用户体验只覆盖一方 |
| 接口缺字段意味着产品机会吗？ | [机会核查 / Opportunity](examples/beta-final-2026-11-24/opportunity.md) | 配置可能已解决，独立需求未证实 |

第一行展示当前宿主工作方式，后四行是 1.0 Beta 历史研究，保留失败、重试与独立复核。The first row illustrates current host research. The four Beta records include failed attempts, retries and source reviews. Historical access does not certify current retrieval.

## 使用与维护 · Use and maintain

- **研究** · [示例问题 / Prompts](examples/vantage-1.0.md) · [可复测问题 / Evaluation queries](../evals/retrieval-matrix.json)
- **可选工具** · [交互协议与导出 / Host protocol](../references/host-protocol.md) · [混合来源 / Hybrid registry](../config/sources-hybrid.yaml)
- **访问问题** · [来源说明 / Access](source-access-matrix.md) · [失败处理 / Fallback](source-fallback-playbook.md) · [日期化记录 / Dated snapshot](source-live-status.json)
- **维护** · [目录 / Repository](repository-guide.md) · [架构 / Architecture](architecture.md) · [验证 / Validation](validation.md) · [参与开发 / Contributing](../CONTRIBUTING.md)

## 历史档案 · Archive

- [Beta 验收 / Beta acceptance](beta-final-closure.md) · [候选版评测 / RC evaluation](rc-release-readiness.md) · [1.0 开发审计 / Development audit](vantage-1.0.md)
- [2026-10-04 早期样例 / Early runs](examples/2026-10-04/README.md) · [自适应回放 / Adaptive replay](adaptive-research.md) · [设计决策 / ADRs](adr/README.md)

原始研究材料放在被忽略的 `runs/`，发布前只选取必要、可分享的摘录。Keep raw runs private. Publish only reviewed excerpts and links.
