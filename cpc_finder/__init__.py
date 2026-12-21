"""将查询文本解析为选手搜索或详情请求，生成聊天回复。"""

import re
from urllib.parse import urlencode
from uuid import UUID

import httpx
from pydantic import ValidationError

from .api import PAGE_SIZE, STUDENT_URL, Contest, Result, SearchResult, Student, fetch
from .i18n import DEFAULT_LOCALE, t

_PROFILE = re.compile(
    r"(?:https://cpcfinder\.com/student/)?"
    r"([a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12})/?(?:[?#]\S*)?",
    re.IGNORECASE,
)


async def lookup_student(
    client: httpx.AsyncClient, query: str, locale: str = DEFAULT_LOCALE
) -> str:
    """按姓名和可选学校搜索，或通过选手 ID、主页链接直接查询。

    Args:
        client: 访问 CPC Finder 的异步客户端。
        query: 指令参数或工具传入的查询文本，不包含指令名。
        locale: 聊天会话语言。

    Returns:
        唯一选手的成绩、待确认的候选列表、用法或错误提示。
    """
    if not isinstance(query, str):
        return t("help", locale)
    query = " ".join(query.split())
    if not query or query.lower() in {"help", "帮助", "?"}:
        return t("help", locale)

    profile = _PROFILE.fullmatch(query)
    student_id = UUID(profile[1]) if profile else None
    try:
        if student_id is None:
            if "://" in query or len(query) > 128:
                return t("help", locale)
            name, _, school = query.partition(" ")
            params = {"name": name}
            if school:
                params["school"] = school
            results = await fetch(
                client, "", SearchResult, current=1, pageSize=PAGE_SIZE, **params
            )
            if not results.data and results.total == 0:
                return t("not_found", locale)
            if not results.data or len(results.data) > results.total:
                return t("unavailable", locale)
            if results.total > 1:
                lines = [t("matches", locale, total=results.total)]
                candidates = results.data[:PAGE_SIZE]
                for item in candidates:
                    lines.append(
                        f"{item.name} · {item.school_name}\n/cpc {item.student_id}"
                    )
                if results.total > len(candidates):
                    url = f"{STUDENT_URL}?{urlencode(params)}"
                    lines.append(t("more", locale, url=url))
                return "\n".join(lines)
            student_id = results.data[0].student_id

        student = (await fetch(client, f"/{student_id}", Result[Student])).data
    except httpx.TimeoutException:
        return t("timeout", locale)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 404 and student_id is not None:
            return t("not_found", locale)
        if exc.response.status_code == 429:
            return t("rate_limit", locale)
        return t("unavailable", locale)
    except (httpx.RequestError, ValidationError):
        return t("unavailable", locale)

    if student.student_id != student_id:
        return t("unavailable", locale)
    try:
        records = await fetch(client, f"/{student_id}/awards", Result[list[Contest]])
    except (httpx.HTTPError, ValidationError):
        return _format_student(student, None, locale)
    return _format_student(student, records.data, locale)


def _format_student(
    student: Student, matches: list[Contest] | None, locale: str
) -> str:
    """展示选手统计和最近三场比赛，区分没有参赛记录与记录获取失败。"""
    rating = f"{student.rating:.2f}" if student.rating is not None else "—"
    lines = [
        f"{student.name} · {student.school_name}",
        t("stats", locale, rank=student.rank or "—", rating=rating),
        t(
            "podiums",
            locale,
            first=student.champion_count,
            second=student.sec_count,
            third=student.thi_count,
        ),
        t(
            "medals",
            locale,
            gold=student.gold_count,
            silver=student.silver_count,
            bronze=student.bronze_count,
        ),
    ]
    if matches is None:
        lines.append(t("records_error", locale))
    elif not matches:
        lines.append(t("no_records", locale))
    else:
        lines.append(t("recent", locale, count=len(matches)))
        recent = sorted(matches, key=lambda match: match.date, reverse=True)[:3]
        for match in recent:
            parts = [match.team_name]
            if match.rank is not None:
                parts.append(f"#{match.rank}")
            if match.medal:
                parts.append(match.medal)
            if not match.official:
                parts.append(t("unofficial", locale))
            lines.append(f"{match.date} {match.contest_name}\n  {' · '.join(parts)}")
    lines.append(f"{STUDENT_URL}/{student.student_id}")
    return "\n".join(lines)
