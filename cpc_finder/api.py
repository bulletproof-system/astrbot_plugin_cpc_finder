"""读取 CPC Finder 的公开选手、排名与比赛记录。"""

from datetime import date
from uuid import UUID

import httpx
from pydantic import AliasPath, BaseModel, ConfigDict, Field, NonNegativeInt
from pydantic.alias_generators import to_camel

STUDENT_URL = "https://cpcfinder.com/student"
PAGE_SIZE = 8


class Candidate(BaseModel):
    """表示可供用户确认身份的选手，不使用搜索页内的排名。"""

    model_config = ConfigDict(alias_generator=to_camel, str_min_length=1)

    student_id: UUID
    name: str
    school_name: str


class Student(Candidate):
    """表示选手详情页的总排名、评分和奖项统计。"""

    rank: int | None = None
    rating: float | None = None
    champion_count: int
    sec_count: int
    thi_count: int
    gold_count: int
    silver_count: int
    bronze_count: int


class Contest(BaseModel):
    """表示一场比赛的队伍、总榜名次和奖牌。"""

    model_config = ConfigDict(alias_generator=to_camel)

    date: date
    contest_name: str
    team_name: str
    rank: int | None = None
    medal: str | None = None
    official: bool


class Result[T](BaseModel):
    """校验接口响应中的 data 字段及其内容。"""

    data: T


class SearchResult(Result[list[Candidate]]):
    """同时读取当前页和匹配总数，避免把单页误判为唯一结果。"""

    total: NonNegativeInt = Field(validation_alias=AliasPath("pagination", "total"))


async def fetch[T: BaseModel](
    client: httpx.AsyncClient, path: str, model: type[T], **params: str | int
) -> T:
    """向选手接口发起 GET 请求并校验响应。

    Args:
        client: 插件共享的 HTTP 客户端。
        path: 选手列表之后的详情或比赛记录路径。
        model: 用于校验响应的模型。
        **params: 由 HTTP 客户端编码的查询参数。

    Returns:
        符合指定结构的响应对象。

    Raises:
        httpx.HTTPError: 网络或 HTTP 状态异常。
        pydantic.ValidationError: 响应与预期结构不符。
    """
    response = await client.get(
        f"https://cpcfinder.com/api/student{path}", params=params
    )
    response.raise_for_status()
    return model.model_validate_json(response.content)
