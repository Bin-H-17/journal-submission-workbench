# 文件与字段核对工具

在稿件材料已获确认、门户允许准备草稿时使用。Windows、macOS 和 Linux 使用 Python 3.11+，仅需标准库。

```text
python journal-submission/scripts/check_packet.py packet.json observed.json
```

以作品目录的 `demo/packet.json` 和 `demo/observed-ready.json` 为例。实际使用时把 `packet.json` 放在本稿冻结目录的根部。

- `fields` 保存作者确认过的字段。列表顺序有意义，包括作者、关键词、编号和网页展示的上传顺序。明确无资助时可用双方一致的空数组。官方显示格式有合理差异时，为具体页面准备适用的字段投影和确定的期刊角色名称。
- `checks` 指定每一处材料需要核对哪些已确认字段。按期刊盲审和表单要求选择检查位置，作者题名页、主文或合成 PDF、Cover Letter、披露表和网页均可作为来源。线上页面尚未读到的必核字段会报告为缺失。
- `files` 以门户要求顺序记录每个文件的相对路径、角色和审核时计算的 SHA-256。可用 PowerShell 的 `Get-FileHash -Algorithm SHA256 -LiteralPath <path>` 取值并转成小写。更新稿件后重新冻结、上传和取证，重复检查同一草稿。
- `observed.json` 的 `surfaces` 填从最终文件、表单和预览实际读到的字段，`portal_files` 填门户实际显示的名称与角色顺序。独立摘录原始值，保留字段来源。 `portal_status` 记录页面实际状态，无法确认时写 `unverified`。

脚本只比较本地给定数据。它保留姓名与作者顺序中的实质差异，仅放宽空白字符，验证本地文件哈希，再比对线上记录的名称、角色、顺序。远端字节一致性需要下载已上传文件并另行比较哈希。浏览器预览、引文真实性、科学性与期刊合规均需实际核查。退出码 0 表示所列项目一致，1 表示有差异，2 表示文件或输入格式有误。状态字段按原值呈现并交由作者核对。
