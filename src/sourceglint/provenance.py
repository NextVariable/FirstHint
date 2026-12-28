"""Display original publishing surfaces separately from retrieval adapters.

A retrieval route is HOW bytes arrived (``host_web_search``, ``reddit``,
``techmeme``). The original platform is WHERE the content was published and is
derived from the final URL, so a Reddit post read through host search still
reports Reddit as its platform.
"""
from urllib.parse import urlsplit

_DOMAINS = {
    "reddit.com": "Reddit",
    "news.ycombinator.com": "Hacker News",
    "github.com": "GitHub",
    "gist.github.com": "GitHub",
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "producthunt.com": "Product Hunt",
    "x.com": "X",
    "twitter.com": "X",
    "bsky.app": "Bluesky",
    "dev.to": "DEV",
    "qiita.com": "Qiita",
    "arxiv.org": "arXiv",
    "huggingface.co": "Hugging Face",
    "stackoverflow.com": "Stack Overflow",
    "npmjs.com": "npm",
    "pypi.org": "PyPI",
    "crates.io": "Crates.io",
    "gitlab.com": "GitLab",
    "doi.org": "DOI",
    "openalex.org": "OpenAlex",
    "pubmed.ncbi.nlm.nih.gov": "PubMed",
    "doaj.org": "DOAJ",
    "zenodo.org": "Zenodo",
    "datacite.org": "DataCite",
    "openlibrary.org": "Open Library",
    "archive.org": "Internet Archive",
    "clinicaltrials.gov": "ClinicalTrials.gov",
    "central.sonatype.com": "Maven Central",
    "nuget.org": "NuGet",
    "rubygems.org": "RubyGems",
    "hub.docker.com": "Docker Hub",
    "apps.apple.com": "App Store",
    "lemmy.world": "Lemmy",
    "v2ex.com": "V2EX",
    "juejin.cn": "Juejin",
    "weibo.com": "Weibo",
    "weibo.cn": "Weibo",
    "bilibili.com": "Bilibili",
    "douyin.com": "Douyin",
    "zhihu.com": "Zhihu",
    "zenn.dev": "Zenn",
    "note.com": "note",
    "itmedia.co.jp": "ITmedia",
    "sspai.com": "SSPAI",
    "makuake.com": "Makuake",
    "techmeme.com": "Techmeme",
    "polymarket.com": "Polymarket",
    "linkedin.com": "LinkedIn",
    "tiktok.com": "TikTok",
    "instagram.com": "Instagram",
    "threads.net": "Threads",
    "threads.com": "Threads",
    "pinterest.com": "Pinterest",
    "telegram.me": "Telegram",
    "t.me": "Telegram",
    "truthsocial.com": "Truth Social",
    "stocktwits.com": "StockTwits",
    "trustpilot.com": "Trustpilot",
    "amazon.com": "Amazon",
    "facebook.com": "Meta",
    "xiaohongshu.com": "Xiaohongshu",
    "xhslink.com": "Xiaohongshu",
    "digg.com": "Digg",
    "finance.yahoo.com": "Yahoo Finance",
    "uspto.gov": "USPTO",
    "patents.google.com": "Google Patents",
    "sec.gov": "SEC EDGAR",
    "worldbank.org": "World Bank",
    "lever.co": "Lever",
    "greenhouse.io": "Greenhouse",
    "ashbyhq.com": "Ashby",
    "steamcommunity.com": "Steam",
    "store.steampowered.com": "Steam",
}


def original_platform(url: str) -> str:
    host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
    for domain, label in _DOMAINS.items():
        if host == domain or host.endswith("." + domain):
            return label
    return host or "Unidentified platform"
