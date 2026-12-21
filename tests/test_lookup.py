"""用本地响应验证选手身份、排名和接口异常的处理。"""

from unittest import IsolatedAsyncioTestCase

import httpx

from cpc_finder import lookup_student

STUDENT_ID = "11111111-1111-4111-8111-111111111111"
PROFILE = f"https://cpcfinder.com/student/{STUDENT_ID}"
CANDIDATE = {"studentId": STUDENT_ID, "name": "张三", "schoolName": "甲大学"}
STUDENT = {
    **CANDIDATE,
    "rank": 42,
    "rating": 1200.1254,
    "championCount": 1,
    "secCount": 0,
    "thiCount": 0,
    "goldCount": 2,
    "silverCount": 1,
    "bronzeCount": 0,
}


class LookupTest(IsolatedAsyncioTestCase):
    """验证聊天指令和大模型工具共用的查询行为。"""

    async def test_unique_match_uses_profile_rank_and_latest_contests(self):
        """验证学校筛选、总排名来源和乱序比赛的展示范围。"""
        contests = [
            {
                "date": f"2025-01-{day:02}",
                "teamName": "示例队",
                "contestName": f"第{day}场",
                "rank": 7,
                "official": True,
            }
            for day in (1, 3, 2, 4)
        ]

        def respond(request: httpx.Request) -> httpx.Response:
            """模拟筛选排名与详情总排名不同的公开记录。"""
            if request.url.path == "/api/student":
                self.assertEqual(request.url.params["name"], "zs")
                self.assertEqual(request.url.params["school"], "甲大学")
                return httpx.Response(
                    200,
                    json={
                        "data": [{**CANDIDATE, "rank": 1}],
                        "pagination": {"total": 1},
                    },
                )
            if request.url.path == f"/api/student/{STUDENT_ID}":
                return httpx.Response(200, json={"data": STUDENT})
            self.assertEqual(request.url.path, f"/api/student/{STUDENT_ID}/awards")
            return httpx.Response(200, json={"data": contests})

        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            text = await lookup_student(client, " zs  甲大学 ")
        self.assertIn("总排名：42", text)
        self.assertIn("1200.13", text)
        self.assertIn("金牌 2", text)
        self.assertLess(text.index("第4场"), text.index("第3场"))
        self.assertLess(text.index("第3场"), text.index("第2场"))
        self.assertNotIn("第1场", text)
        self.assertIn(PROFILE, text)

    async def test_ambiguous_search_never_picks_the_first_result(self):
        """即使当前页只有一名选手，其他页还有匹配时也应要求确认。"""

        def respond(request: httpx.Request) -> httpx.Response:
            """返回一页候选，拒绝未经确认的详情请求。"""
            self.assertEqual(request.url.path, "/api/student")
            return httpx.Response(
                200, json={"data": [CANDIDATE], "pagination": {"total": 2}}
            )

        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            text = await lookup_student(client, "张三")
        self.assertIn("甲大学", text)
        self.assertIn(f"/cpc {STUDENT_ID}", text)
        self.assertIn("查看全部匹配", text)

    async def test_profile_link_keeps_stats_if_contest_request_times_out(self):
        """验证链接只提取 UUID，比赛接口超时不丢失选手详情。"""

        def respond(request: httpx.Request) -> httpx.Response:
            """仅响应不带网页筛选参数的详情请求。"""
            if request.url.path.endswith("/awards"):
                raise httpx.ReadTimeout("timeout")
            self.assertEqual(
                str(request.url), f"https://cpcfinder.com/api/student/{STUDENT_ID}"
            )
            return httpx.Response(200, json={"data": STUDENT})

        async with httpx.AsyncClient(transport=httpx.MockTransport(respond)) as client:
            text = await lookup_student(client, f"{PROFILE}?year=2025")
        self.assertIn("张三", text)
        self.assertIn("暂时无法获取比赛记录", text)
        self.assertIn(PROFILE, text)
