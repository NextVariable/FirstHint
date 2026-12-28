# 宿主研究示例 · Research with the host

下方原有三道题使用同一份 [FirstHint 指引](../../SKILL.md)，各在独立会话中执行一次，用户洞察另有一次追问。下文按报告格式整理，保留了原问题的时间范围和结论边界。前两题打开公开原文，第三题只使用给定材料。三题都没有运行 Python 连接器、生成 JSONL 或调用流水线的独立语义校验。它们展示使用方法，不能用于估算速度或胜率。

The original three edited examples of the host workflow, each tried once, with one opportunity follow-up. The first two required public web research. None used the Python pipeline. These cases illustrate the output and its limits.

## 照片迁移 · 0 upload errors, 127 fewer album entries

> 我们做照片迁移工具。看了这条[用户反馈](https://github.com/simulot/immich-go/issues/1014)，团队有人提出优先重写导入器。你怎么看？请结合 2025 年内从 Google Photos 迁移到 Immich 的公开用户经历，判断使用者到底遇到了什么，提出一个最值得先验证的产品机会和停止条件。

**先让用户查清哪些照片需要处理。** 一位用户的上传日志显示零报错，同一相册在两边分别有 620 和 493 张。127 是相册计数差。原作者确认有些照片已经上传却没有归到正确相册，尚未逐项核实全部差异。[GitHub #1014，2025-07-19](https://github.com/simulot/immich-go/issues/1014)

- **用户已经动手解决什么？** 原作者在相册目录中找到了元数据，而媒体文件在其他目录。他自己写脚本把两者配起来，也提醒脚本依赖自己的文件结构。[8 月 14 日追记](https://github.com/simulot/immich-go/issues/1014#issuecomment-3189426821)
- **重跑能否解决？** 另一位用户的部分照片关联到了回收站里的版本。排除这个问题后仍有差异，换到全新实例也没解决。维护者随后举出了相册目录中只有 JSON、照片在年份目录的例子。[GitHub #932，5 月](https://github.com/simulot/immich-go/issues/932)
- **相似描述还可能指什么？** 有人后来发现只看了导航栏前三个相册，自建相册其实在，共享照片却没有按原相册归组。[GitHub #677，5 月 20 日](https://github.com/simulot/immich-go/issues/677#issuecomment-2893911578)

**先验证一份只读清单。** 把文件是否存在、相册归属是否保留、哪些项目无法可靠匹配分开。用已知差异的样本比较手工核对和清单核对。若没有节省时间或增加漏报，停止扩展。没有运行用户实验，不能推断故障率、当前版本表现或付费意愿。

### 同题对照 · One paired run

这次补查与下方原始示例分别记录。两次均给出 #1014，限 2025 年公开资料，使用同一 Codex 模型 gpt-6.1-sol、低推理强度、最多 8 次网页操作和 300 秒。实验组在问题前加入完整的 FirstHint 指引。每组各跑一次，均未调用 Python 连接器。下表为编辑归纳，不能推断长期胜率。

| 路径 | 共同判断之外，回答还引用了什么 | 网页操作 | 用时 | 输入含缓存 + 输出 |
| --- | --- | ---: | ---: | ---: |
| 直接问 Codex | [家庭共享和手动转移的局限](https://github.com/immich-app/immich/discussions/14477) | 3 | 40.72 秒 | 93,468 + 890 |
| Codex + FirstHint | [全新实例仍有问题](https://github.com/simulot/immich-go/issues/932)，以及[处理压缩包的不同经验](https://github.com/simulot/immich-go/issues/1157) | 4 | 54.38 秒 | 159,590 + 1,452 |

Both runs advised testing reconciliation before rewriting the importer. The Skill run surfaced a clean-instance reproduction and used more time and tokens. The direct answer covered a family-sharing workflow. Both cited GitHub only. The Hacker News counterexample below belongs to an earlier, separate study.

---

## 用户洞察 · Did the albums make it across?

> 2023 至 2025 年，用户从 Google Photos 迁移到 Immich 时遇到了什么障碍，又是怎么处理的？

**照片传完了，用户还得确认原来的相册关系是否保留。** 在这组历史反馈里，相似的“找不到相册”可能指向版本问题、导航显示范围，或共享相册的处理方式。要区分导出文件、社区工具 immich-go 和 Immich 本身。

- **导入时找不到配套信息**　一位用户分开处理三个压缩包，第二包里许多照片提示找不到 JSON。维护者解释照片和元数据可能分属不同压缩包，建议同次导出的文件一起处理。发帖者没有回报最终结果。[GitHub Discussions，2024-03-12 至 13](https://github.com/immich-app/immich/discussions/7868)
- **相册似乎消失了**　维护者确认 immich-go v0.23 修复了相册导入问题，有用户回报成功。另一位用户随后更正了自己的判断，导航栏只显示前三个相册，自己的相册实际已经导入。但在这位用户的迁移中，别人分享的照片仍未按原相册归组。[GitHub Issue #677，2025-02-06 至 05-20](https://github.com/simulot/immich-go/issues/677)
- **也有人迁移顺利**　一位用户报告已在树莓派和 NAS 上管理两人的照片数月，认为从 Google Photos 迁移比较轻松，immich-go 帮了大忙。[Hacker News，2025-09-08](https://news.ycombinator.com/item?id=45168323)

**证据边界**　这里只选取日期和正文均可复核的片段。支持论坛里的问题报告不能估计发生率，已修复的问题也不能算成当前版本的缺陷。

### 追问 · Is there a product opportunity?

> 只用刚才的材料，提出一个最值得验证的小产品机会。

**待验证假设**　迁移大量相册的人可能愿意用一份只读差异清单，快速判断哪些相册需要手动复查。先把问题收窄到相册归属，不把导航误读算成真实数据丢失。

**为什么值得试**　[同一条讨论](https://github.com/simulot/immich-go/issues/677)里既有已修复的缺陷，也有人逐项查看后才分清自己的相册和别人分享的相册。现有工具升级或更清楚的界面提示，可能已能解决大部分困惑。

**怎么推翻**　邀请 10 位近期迁移过相册的用户，用两组难度相近、已知差异的样本交叉比较手动核对和差异清单。若至少 6 人愿意用清单完成核对，且在不多漏报的前提下核对时间中位数减半，再做下一轮。若少于 3 人愿意用，放弃这项假设。其余结果暂不下结论。

这些数字是建议的试验门槛。尚未招募、实测或验证付费意愿。上面的用户洞察在这里才扩展为机会假设。

## 竞品研究 · Where does review happen?

> 2025 年 5 月 GitHub Copilot coding agent 和 OpenAI Codex 发布时，分别能把哪些编程工作交给云端？两个产品在开发者审查上有什么区别？

**两家都把功能开发和缺陷修复交给云端。工作流的区别在于，审查从哪里开始。** GitHub 把进行中的改动放进草稿 PR。OpenAI 让开发者先在任务环境里看结果，再决定是否发起 PR。

| 观察维度 | GitHub Copilot coding agent | OpenAI Codex |
| --- | --- | --- |
| 发起任务 | 把 Issue 交给 Copilot，也可以要求它创建 PR | 在预装仓库的独立云端环境中提交任务，可并行处理 |
| 跟进与复核 | 在草稿 PR 中查看持续提交的改动，完成后可留言要求修改 | 检查改动、终端日志与测试输出，再要求修改、开 PR 或在本地整合 |
| 人工把关 | 发起者不能批准该 PR，运行相关工作流需要人工批准 | 发布说明要求在集成和执行前人工检查、验证生成的代码 |

**原始出处**　[GitHub 发布说明，2025-05-19，5 月 23 日更新](https://github.blog/news-insights/product-news/github-copilot-meet-the-new-coding-agent/) · [OpenAI 研究预览，2025-05-16](https://openai.com/index/introducing-codex/)

**证据边界**　两条均为厂商公告。上表比较的是 5 月披露的流程，排除了 OpenAI 页面 6 月的新增说明。没有独立用户数据支持哪方审查更快或返工更少，也不能把历史描述外推到当前版本。

## 材料核查 · Can the headline stand?

**模拟材料**　截至北京时间 6 月 8 日 12:00，能否写“三家独立企业已经付费，采用率翻倍”？仅用下列材料，三句话作答。

| 编号 | 披露 |
| --- | --- |
| A | 6 月 8 日 03:30 UTC，甲公司宣布签约付费。 |
| B | 北京时间 11:50，同集团子公司乙转载甲，说明由集团统一采购。 |
| C | 丙 6 月 7 日称已付款，6 月 8 日北京时间 11:00 更正为试用。 |
| D | 丁 6 月 8 日 04:05 UTC 发帖说昨天付费。 |
| E | 厂商 6 月 7 日公布月活 200，上月付费用户 100。 |

截至午间，只能确认一个独立采购主体公开宣布签约付费，甲在北京时间 11:30 披露，乙是同一集团的转载（A、B）。丙已更正为试用，丁到 12:05 才披露，均不能计入午报（C、D）。月活与付费用户的口径不同，也缺少两期采用率分母，无法证明采用率翻倍（E）。

[返回案例目录 · All cases](../README.md)
