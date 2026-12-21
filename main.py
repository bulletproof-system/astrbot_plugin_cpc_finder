import httpx
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.star import Context, Star
from astrbot.core.star.filter.command import GreedyStr

from .cpc_finder import lookup_student


class CPCFinderPlugin(Star):
    """为 AstrBot 的聊天指令和大模型工具提供 CPC Finder 选手查询。"""

    def __init__(self, context: Context) -> None:
        """创建插件实例并复用异步 HTTP 连接。"""
        super().__init__(context)
        self.client = httpx.AsyncClient(timeout=8.0)

    @filter.command("cpc", alias={"cpcfinder"})
    async def cpc(self, event: AstrMessageEvent, query: GreedyStr):
        """查询 ICPC / CCPC 选手：/cpc 姓名 [学校] 或 /cpc 选手ID。"""
        yield event.plain_result(await self.cpc_finder(event, query))

    @filter.llm_tool(name="cpc_finder")
    async def cpc_finder(self, event: AstrMessageEvent, query: str = "") -> str:
        """查询 CPC Finder 的 ICPC / CCPC 选手排名、奖牌和近期比赛。若有多名候选，请让用户确认选手。

        Args:
            query(string): 姓名或拼音首字母，空格后可附学校；也可直接传选手 UUID 或 CPC Finder 选手链接。

        Returns:
            选手详情、候选列表或查询提示。
        """
        config = self.context.get_config(event.unified_msg_origin)
        locale = config.get("platform_settings", {}).get("locale", "zh-CN")
        return await lookup_student(self.client, query, locale)

    async def terminate(self) -> None:
        """在插件停用时释放连接池。"""
        await self.client.aclose()
