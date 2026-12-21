"""按会话语言提供选手查询的回复文案。"""

DEFAULT_LOCALE = "zh-CN"

_MESSAGES = {
    "zh-CN": {
        "help": (
            "CPC Finder 选手查询\n"
            "/cpc <姓名或拼音首字母> [学校]\n"
            "/cpc <选手 ID 或选手详情链接>\n"
            "例如：/cpc 张伟 重庆移通学院"
        ),
        "not_found": "未找到匹配的选手，请核对姓名、学校或选手 ID。",
        "matches": "共找到 {total} 名选手，请补充学校或复制对应指令查询：",
        "more": "查看全部匹配：{url}",
        "stats": "CPC Finder 总排名：{rank} · 评分：{rating}",
        "podiums": "冠军 {first} · 亚军 {second} · 季军 {third}",
        "medals": "金牌 {gold} · 银牌 {silver} · 铜牌 {bronze}",
        "recent": "共 {count} 场比赛，最近记录：",
        "unofficial": "非正式队伍",
        "no_records": "暂无比赛记录。",
        "records_error": "暂时无法获取比赛记录，可打开选手主页查看。",
        "timeout": "CPC Finder 查询超时，请稍后重试。",
        "rate_limit": "CPC Finder 请求过于频繁，请稍后再试。",
        "unavailable": "暂时无法获取 CPC Finder 选手信息，请稍后重试。",
    },
    "en-US": {
        "help": (
            "CPC Finder\n"
            "/cpc <name or pinyin initials> [school]\n"
            "/cpc <student ID or profile URL>\n"
            "Example: /cpc 张伟 重庆移通学院"
        ),
        "not_found": "No match. Check the name, school or student ID.",
        "matches": "Found {total} players. Add a school or copy a command below:",
        "more": "All matches: {url}",
        "stats": "CPC Finder rank: {rank} · Rating: {rating}",
        "podiums": "1st: {first} · 2nd: {second} · 3rd: {third}",
        "medals": "Gold: {gold} · Silver: {silver} · Bronze: {bronze}",
        "recent": "Recent contests ({count} total):",
        "unofficial": "Unofficial team",
        "no_records": "No contests recorded.",
        "records_error": "Contest history unavailable. See the player profile.",
        "timeout": "CPC Finder timed out. Please try again later.",
        "rate_limit": "Too many requests to CPC Finder. Please try again later.",
        "unavailable": "CPC Finder is unavailable. Please try again later.",
    },
}


def t(key: str, locale: str = DEFAULT_LOCALE, **params: object) -> str:
    """按会话语言填充文案，缺少翻译时使用中文。"""
    template = _MESSAGES.get(locale, {}).get(key)
    if template is None:
        template = _MESSAGES[DEFAULT_LOCALE][key]
    return template.format(**params)
