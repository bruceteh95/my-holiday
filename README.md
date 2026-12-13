# my-holiday

马来西亚公共假期和学校假期，中文名、马来文名都有，按州属分开，每月自动更新。任何人都可以免费使用，直接读取 [`dist/MY.json`](dist/MY.json)：

```
https://raw.githubusercontent.com/bruceteh95/my-holiday/main/dist/MY.json
```

## 资料从哪里来

| 部分 | 来源 | 更新方式 |
|---|---|---|
| 公共假期（16 个州属） | [vacanza/holidays](https://github.com/vacanza/holidays)（MIT） | GitHub Actions 每月 1 号自动跑 |
| 中文名 | `data/names_zh.json` | 有新名字时手动补 |
| 更正（库没有的、库算错的） | `data/manual.json` 的 `add` / `remove` | 手动 |
| 学校假期 | `data/manual.json` 的 `school` | 每年手动更新一次 |

生成的文件包含去年到后年共 4 年。2028 年以后的回教节日政府还没公布，名字后面会有「（预估）」，等库更新后会自动换成正式日期。

## 维护

- **每年教育部公布学校假期后**：在 `data/manual.json` 的 `school` 加上新的一年，A 组（吉打、吉兰丹、登嘉楼）和 B 组各一份。
- **政府临时加假期（例如选举）或库算错**：在 `add` / `remove` 加一条。`states` 留空 `[]` 表示全国。
- **Actions 失败、写着「这些假期名还没有中文」**：把列出的英文名加到 `data/names_zh.json`。

改了 `data/` 里的文件提交后，Actions 会自动重新生成；也可以在 Actions 页面按「Run workflow」手动跑。

## 已知问题

- 库（0.110）还把吉打当成星期五、六休息，但吉打 2025 年起改成星期六、日，所以吉打的补假可能算错。2026 年的已在 `remove` 里更正，以后每年要对一下吉打的官方公报。
- 少数补假（例如吉兰丹、登嘉楼 2026-03-08 的可兰经降世日补假）还没和政府公报逐一核对，以公报为准。发现错误欢迎开 Issue。

## 本机运行

```
pip install -r requirements.txt
python -m unittest test_generate.py
python generate.py --check
```

## 文件格式（`dist/MY.json`）

- `public`：`date`、`name`（中文）、`local`（马来文）、`states`（`"*"` 表示全国，否则是州代码列表）、`estimated`（预估才有）
- `school`：`start`、`end`、`name`、`local`、`group`（`A` / `B`）
- `states`：州代码 → 中文名；`schoolGroupA`：属于 A 组的州

## 授权

公共假期日期来自 [vacanza/holidays](https://github.com/vacanza/holidays)（MIT 授权）。资料仅供参考，正式假期以政府公报为准。
