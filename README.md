# CPC Finder 选手查询

在 AstrBot 聊天中查询 [CPC Finder](https://cpcfinder.com/student) 收录的 ICPC / CCPC 选手。发送 `/cpc 张伟` 搜索，或用 `/cpc 张伟 重庆移通学院` 限定学校。指令不依赖大模型。

## 安装

需要 AstrBot `>=4.29.4,<5`、Python 3.12 或更高版本，以及能访问 `https://cpcfinder.com` 的网络环境。无需 API 密钥或插件配置。

- **ZIP 安装**：在 AstrBot WebUI 的插件管理中选择「安装插件（+）」→「从文件安装」，上传插件 ZIP 包。
- **源码安装**：将插件放到 AstrBot 的 `data/plugins/astrbot_plugin_cpc_finder/`，确保该目录下能直接看到 `main.py` 和 `metadata.yaml`。运行依赖见 `requirements.txt`。在 AstrBot 中重载插件或重启服务。

启用后发送 `/cpc` 查看用法。示例中的 `/` 是唤醒前缀，请按机器人的实际设置替换。

## 查询选手

`/cpcfinder` 与 `/cpc` 等效。

| 指令 | 用途 |
| --- | --- |
| `/cpc 张伟` | 按姓名搜索 |
| `/cpc zw 重庆移通学院` | 按拼音首字母和学校搜索 |
| `/cpc 9d515940-5a10-4cbf-bfc9-877eeae0b63d` | 用选手 ID 直接查询 |
| `/cpc https://cpcfinder.com/student/9d515940-5a10-4cbf-bfc9-877eeae0b63d` | 用选手主页链接直接查询 |

搜索时，第一个空格前是姓名或拼音首字母，其余文本作为学校关键词。姓名含空格时可直接使用选手 ID 或主页链接。

- **多名匹配**：显示匹配总数和前 8 名候选的姓名、学校及可复制的 `/cpc <选手 ID>` 指令。还有其他匹配时附上完整搜索结果链接。插件不会自动选取第一名。
- **唯一匹配**：显示姓名、学校、CPC Finder 总排名和评分、冠亚季军次数、金银铜牌数、最近 3 场比赛及选手主页。比赛中的 `#` 表示队伍在该场比赛的总榜名次，非正式队伍会单独标注。
- **比赛记录获取失败**：仍返回选手详情和主页链接，不把请求失败当作没有参赛记录。

## 大模型工具

插件注册 `cpc_finder` 工具。启用该工具后，支持工具调用的模型可通过 `query` 参数查询，例如 `{"query":"张伟 重庆移通学院"}`。`query` 的内容与 `/cpc` 后面的参数相同，不含指令名。

## 数据来源

插件向 CPC Finder 发送搜索关键词或选手 ID，不需要发送聊天账号、群号或会话历史。指令回复支持中文和英文，选手姓名、学校、赛事名等字段保留接口原文。

| GET 接口 | 用途 |
| --- | --- |
| `/api/student` | 使用 `name` 和可选的 `school` 搜索，依据 `pagination.total` 判断是否唯一 |
| `/api/student/{studentId}` | 读取选手详情及总排名，不使用搜索列表中的筛选排名 |
| `/api/student/{studentId}/awards` | 读取比赛记录并按日期倒序展示 |

## 本地测试

在插件根目录运行，无需启动 AstrBot 或访问 CPC Finder：

```bash
uv run --python 3.12 --with-requirements requirements.txt python -m unittest discover -s tests -v
```
