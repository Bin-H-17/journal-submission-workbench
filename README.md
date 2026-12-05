# 投稿一条龙

投稿一条龙是一个面向学术作者的 Codex Skill。输入已过作者审读的稿件和目标期刊后，它查当期作者指南，复核引文与署名、准备投稿材料，在独立 Chrome 中办理草稿，并带作者核对最终材料与页面。

首个公开预发行版。Skill 提供工作流程和人工交接说明，核对脚本读取本地摘录与冻结文件。

## 安装与使用

将 `journal-submission/` 复制到个人技能目录 `~/.agents/skills/`，或放入项目的 `.agents/skills/`。用 `$journal-submission` 或下述自然语言调用，附上稿件或工作目录。[Codex 技能安装说明](https://learn.chatgpt.com/docs/build-skills)

> 开启投稿一条龙。老师和同学已经看过稿件，目标期刊是……。请走到作者最终确认页。

## 离线演示

使用 Python 3.11 或更新版本，无需安装第三方库。演示使用虚构的 *Journal of Applied Iteration* 稿件、测试邮箱和两份本地门户摘录，适合在无账户、无网络环境演示。真实稿件可以复用同一核对工具。

```powershell
python journal-submission/scripts/check_packet.py demo/packet.json demo/observed-with-errors.json
python journal-submission/scripts/check_packet.py demo/packet.json demo/observed-ready.json
python -m unittest discover -s tests -v
```

第一条复现作者顺序、通讯邮箱、基金编号、声明表和上传文件错配。第二条以复核后的摘录对照冻结包，显示草稿已可供作者终检。将检查和恢复结果连同草稿状态一并报告。演示页面记录的是构造的输入，运行过程中只读取本地文件。

## 工程结构

| 路径 | 用途 |
| --- | --- |
| `journal-submission/SKILL.md` | 触发入口、执行范围与作者接手点 |
| `journal-submission/references/` | 期刊适配、稿件与引文、浏览器、字段核对 |
| `journal-submission/scripts/check_packet.py` | 核对冻结包、字段和文件版本 |
| `demo/` | 可复跑的输入、稿件和演示讲稿 |
| `tests/` | 作者排序、遗漏字段、篡改文件、目录边界和退出码回归 |

## 许可

本项目使用 [MIT License](LICENSE)。

## 参考资料

- 期刊要求表和正式作者指南的分层参考了 [Journal Formatting Skill](https://github.com/tzc-abc/journal-formatting-skill)。
- 引文复核采用出版者页面及正式版本，检索时可用 [Crossref REST API](https://github.com/CrossRef/rest-api-doc)。
- 作者、单位、基金、利益冲突和贡献角色的字段设计参考 [NISO JATS4R Recommendations](https://jats4r.niso.org/recommendations/)。
