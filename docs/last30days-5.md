# FirstHint 与 last30days 的公开检索能力

## 当前实现

扩展配置从 43 个增至 45 个公开连接器候选，另有宿主搜索。新增掘金文章搜索及 V2EX 帖子检索。两条都可免密钥调用。使用扩展配置、cn 市场和 zh 语言，向宿主明确请求这两个来源。日常 Skill 也可直接用宿主工具查原文。

- 掘金仅返回带日期的标题和摘要。检索 Codex 时，取回 5 条摘要。[样例](https://juejin.cn/post/7723919145222619136)
- V2EX 先用 SOV2EX 发现主题，再向 V2EX 核对原帖，每次最多两篇。相同检索取回 2 条正文。[样例](https://www.v2ex.com/t/1261339)
- 以上为单次探针，窗口从 2026-11-30 00:00 到 2026-12-29 00:00 UTC。没有抓取评论正文。索引命中、摘要和通过原站核实的帖子应分开计数。
- Reddit 归档不可用或被限流时停止后续分片，保留已有结果。仍需宿主或已获授权的渠道查找原帖。微博、知乎、B 站、抖音仍为宿主网页路径。

## 改动前的逐项对照

2026-12-29 源码快照 · [FirstHint 8460015](https://github.com/NextVariable/FirstHint/tree/8460015b68378a987c11bb5330b2cc1c9156f306) · [last30days v5.1.2](https://github.com/mvanhorn/last30days-skill/tree/d95277f2d684b4004383158cd71772e82dfd5cdb)

**最值得补的是从一个问题找到可核对原帖的能力。** 上游 [`--search` 接受 38 个名称](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/pipeline.py#L690-L726)，其中有本地资料、聚合检索和复用 YouTube 的播客。FirstHint 的[扩展配置](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/config/sources-expanded.yaml)列出 43 个候选连接器和宿主搜索。两者都不能据此计算实际联网平台数。下表逐项核对这 38 个名称，按快照中的代码和启用条件归类，未做全量在线验收。

| 上游来源 | last30days 的路径 | FirstHint 快照 |
| --- | --- | --- |
| Reddit、Hacker News、GitHub、DEV、Polymarket、StockTwits、arXiv、Techmeme、YouTube、Digg（10） | 均有免密钥途径。后四项需要对应 CLI 或 yt-dlp。StockTwits 受题材限制。 | 有公开路径。arXiv 和 Techmeme 直接读取接口或订阅源。YouTube、Digg 要安装工具，Digg 在扩展配置外。StockTwits 需股票代码。 |
| TikTok、Instagram（2） | [网页找链接，再由 yt-dlp 读取](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/env.py#L2157-L2208)。 | [无需供应商密钥的提取器](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/src/sourceglint/connectors/parity_sources.py#L1023-L1069)只处理已知公开链接。两个适配器默认关闭。 |
| X、Bluesky、Truth Social、小红书、Trustpilot、Threads、Pinterest、LinkedIn、Meta 广告库、Telegram（10） | 多数需授权、宿主能力或服务商。[Threads 另有未登录浏览器检索](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/threads.py#L1-L25)。 | [专用路线](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/src/sourceglint/application/runtime.py#L108-L209)需相应凭据或会话许可。Telegram 还要指定频道。计费请求默认预算为零。 |
| Amazon（1） | treg 或 Bright Data，需服务授权。 | [默认运行器无法约束费用](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/src/sourceglint/connectors/parity_sources.py#L1263-L1274)，专用路径不可用，单填密钥无效。 |
| V2EX、掘金、哔哩哔哩、微博、知乎、抖音（6） | [V2EX 用社区索引找帖、原站读回复](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/v2ex.py#L1-L20)。掘金、B 站、微博、知乎尝试公开接口。[抖音只做站点搜索](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/juejin.py#L312-L381)。 | 本快照中六项均列为[宿主网页检索](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/config/source_catalog.yaml#L96-L107)。 |
| DripStack、Trendshift、FXMacroData（3） | [按需启用](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/pipeline.py#L849-L890)，分别提供财经文章线索、仓库榜单和宏观数据。宏观数据免密钥仅限美元。 | 未发现对应专用连接器。榜单或文章摘要单独不能证明用户采用。 |
| podcasts、jobs、news_rss、grounding、perplexity、corpus（6） | 分别提供 YouTube 长访谈、招聘、新闻订阅、网页检索、授权聚合检索和本地资料。 | 有 YouTube、Lever／Greenhouse／Ashby、指定订阅源、宿主网页搜索和给定材料分析。缺播客专项发现、通用新闻订阅聚合、Perplexity 后端和本地目录检索。 |

[上游运行条件](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/pipeline.py#L788-L965)还取决于工具、题材、账户及显式选择。[USPTO 专利和 Yahoo Finance 行情](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/last30days.py#L6369-L6384)随企业研究附加，未计入 38 项。FirstHint 已有 USPTO 检索，Yahoo Finance 走公开网页。

## 先改什么

1. **优先挽回失败的公开检索。** [上游 Reddit](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/reddit_keyless.py#L7-L42)同时利用原帖链接、站内搜索、社区列表和网页检索。FirstHint 已有 RSS、归档和宿主补查。先测 RSS 失败后能否拿到有日期的原帖正文，再测 V2EX 和掘金。只取到摘要的结果保留为线索。
2. **比较交付给用户的答案。** 上游本地引擎[排序、聚类](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/scripts/lib/pipeline.py#L3926-L3971)后由[宿主综合](https://github.com/mvanhorn/last30days-skill/blob/d95277f2d684b4004383158cd71772e82dfd5cdb/skills/last30days/SKILL.md#L167-L173)。FirstHint [默认直接由宿主研究](https://github.com/NextVariable/FirstHint/blob/8460015b68378a987c11bb5330b2cc1c9156f306/SKILL.md#L13-L29)。评测应分开记录检索结果和最终报告，按独立原帖、反例、可核对结论及总耗时判断改进。单跑 CLI 的 JSON 只评检索。
