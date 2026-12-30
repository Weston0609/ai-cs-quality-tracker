# AI 客服回答质量统计器 — 新手开发文档

欢迎使用「AI 客服回答质量统计器」练习项目！
本项目已经帮你搭好了**文件读取、主流程串联、报告打印与保存**等基础架子，零第三方依赖（纯 Python 标准库），你可以把全部精力放在**配置规则**和**编写核心分析逻辑**上。

---

## 1. 项目是怎么跑起来的？

整个程序的数据流非常简单，一共 4 步：

```text
data/sample_logs.csv  (原始客服聊天记录)
        │
        ▼  data_loader.py 自动读取并转好数据类型
  records (记录列表)
        │
        ▼  传入你写的 analyzer.py（读取 config.py 里的参数）
  stats (整体统计) + details (单条打分明细)
        │
        ▼  data_loader.py 自动排版输出
  控制台打印报告 / 可选保存为 JSON 文件
```

---

## 2. 目录与文件分工

| 文件路径 | 作用 | 你需要修改吗？ |
| :--- | :--- | :--- |
| `config.py` | **参数与设置区**：存放及格分、超时阈值、关键词、加减分与等级规则 | **需要填写** |
| `analyzer.py` | **核心分析区**：包含 3 个留空的核心函数，按注释提示自己写 | **需要编写** |
| `data_loader.py` | **基础工具**：读取 CSV、转换数字、美化打印报告、导出 JSON | 不需要改 |
| `main.py` | **主程序入口**：把上面所有步骤串起来执行 | 不需要改 |
| `data/sample_logs.csv` | **示例数据**：6 条模拟客服问答记录，用来测试你的代码 | 可选（以后换自己的数据） |

---

## 3. 先看懂输入数据长什么样

`data_loader.py` 已经帮你把 `sample_logs.csv` 读成了 Python 里的 **列表（`list`）**，列表里的每一项都是一个 **字典（`dict`）**，代表一条客服对话：

```python
{
    "id": "1",                                      # 编号（字符串 str）
    "user_question": "我的快递怎么还没到？",          # 用户问题（字符串 str）
    "ai_answer": "您好，非常抱歉让您久等了！...",     # AI 回答（字符串 str）
    "response_time_sec": 1.2,                       # 响应时间，单位秒（小数 float，缺失时为 None）
    "user_rating": 5                                # 用户评分 1~5（整数 int，缺失时为 None）
}
```

> 小提示：每次运行 `python main.py` 时，程序都会在屏幕上自动打印出第 1 条数据，方便你随时对照字段名。

---

## 4. 动手第一步：填写 `config.py` 参数

打开 `config.py`，把里面的 `None`、空列表 `[]`、空字典 `{}` 替换成你自己的标准。

| 参数名 | 含义 | 数据类型 | 填写格式示例（数值可自由设计） |
| :--- | :--- | :--- | :--- |
| `INPUT_FILE_PATH` | 输入数据文件路径 | 字符串 `str` | `"data/sample_logs.csv"` |
| `OUTPUT_REPORT_PATH` | 输出 JSON 路径（留空不保存） | 字符串 `str` | `""` 或 `"output/report.json"` |
| `PASS_SCORE` | 及格线 / 合格分 | 数字 `int`/`float` | `60` |
| `MAX_RESPONSE_TIME` | 最大允许响应时间（秒） | 数字 `int`/`float` | `3.0` |
| `MIN_ANSWER_LENGTH` | 回答最少字数 | 整数 `int` | `10` |
| `MAX_ANSWER_LENGTH` | 回答最多字数 | 整数 `int` | `500` |
| `POLITE_KEYWORDS` | 礼貌用语 / 加分关键词 | 列表 `list` | `["您好", "请问", "感谢"]` |
| `BAD_KEYWORDS` | 违规词 / 敷衍词 | 列表 `list` | `["不知道", "自己看"]` |
| `SCORE_RULES` | 初始分、加分、扣分规则 | 字典 `dict` | `{"初始分": 100, "超时扣分": 10}` |
| `GRADE_THRESHOLDS` | 等级名称及最低分要求 | 字典 `dict` | `{"优秀": 90, "良好": 75, "合格": 60}` |

**填写注意**：所有引号 `""`、逗号 `,`、冒号 `:`、括号 `[]` `{}` 必须使用**英文半角输入法**。

---

## 5. 动手第二步：完成 `analyzer.py` 核心代码

打开 `analyzer.py`，先删掉函数末尾的 `raise NotImplementedError(...)`，再按下面 3 个关卡逐个攻破：

### 关卡 1：`evaluate_single_reply(record)` — 给单条回答打分

- **输入**：一条记录字典 `record`
- **目标输出**：返回一个字典，建议包含这 5 个键：
  - `"id"`：记录编号
  - `"score"`：计算后的最终得分
  - `"passed"`：是否及格（`True` 或 `False`）
  - `"grade"`：评级文字（如 `"优秀"`、`"不合格"`）
  - `"issues"`：问题列表（如 `["回复超时", "包含违规词: 不知道"]`）
- **实现思路**：
  1. 从 `record` 里取出回答内容、响应时间、用户评分。
  2. 初始化得分变量 `score`（从 `config.SCORE_RULES` 里拿初始分）和一个空列表 `issues = []`。
  3. 逐项判断并加减分：
     - **字数检查**：用 `len()` 判断回答长度是否小于 `config.MIN_ANSWER_LENGTH` 或大于 `config.MAX_ANSWER_LENGTH`。
     - **耗时检查**：先确认响应时间不是 `None`，再判断是否大于 `config.MAX_RESPONSE_TIME`。
     - **关键词检查**：用 `for` 循环遍历 `config.POLITE_KEYWORDS` 和 `config.BAD_KEYWORDS`，检查词有没有出现在回答里。
     - **用户评分**（可选）：结合 `record["user_rating"]` 决定是否加分或扣分。
  4. 判断是否及格：比较 `score >= config.PASS_SCORE`。
  5. 判断等级：用 `if / elif / else` 从最高分档位往下匹配 `config.GRADE_THRESHOLDS`。
  6. `return` 整理好的字典。

### 关卡 2：`calculate_statistics(evaluated_list)` — 汇总整体数据

- **输入**：一个列表 `evaluated_list`，里面每一项都是关卡 1 返回的结果字典。
- **目标输出**：返回一个整体统计字典，比如包含总对话数、平均分、合格率、各等级人数、高频问题统计。
- **实现思路**：
  1. **安全检查**：如果 `evaluated_list` 为空（`if not evaluated_list:`），直接返回 `{}`，防止后面除以 0 报错。
  2. 算出总条数 `total = len(evaluated_list)`。
  3. 准备统计用的初始变量：总分 `0`、合格数 `0`、等级计数字典 `{}`、问题计数字典 `{}`。
  4. 用 `for` 循环遍历 `evaluated_list`：
     - 累加每条记录的分数；
     - 如果该条记录合格，合格数加 1；
     - 统计该条记录的等级出现次数；
     - 再用一层小 `for` 循环遍历该条记录的 `issues` 列表，统计每种问题出现的次数。
  5. 计算平均分（`总分 / 总条数`）和合格率（`合格数 / 总条数 * 100`），可用 `round(..., 2)` 保留两位小数。
  6. `return` 汇总字典。

### 关卡 3：`run_analysis(records)` — 串联整个流程

- **输入**：全部原始记录列表 `records`
- **目标输出**：同时返回两个结果：`return stats, details`
- **实现思路**：
  1. 建一个空列表 `details = []`。
  2. 用 `for` 循环遍历 `records`，对每一条调用 `evaluate_single_reply(...)`，并用 `.append()` 放进 `details`。
  3. 把 `details` 传给 `calculate_statistics(details)` 得到 `stats`。
  4. `return stats, details`。

---

## 6. Python 新手语法速查表（本项目高频用到）

忘记怎么写的时候，直接对照这里拼积木：

```python
# 1. 从字典里取值
text = record["ai_answer"]

# 2. 读取 config.py 里的参数
limit = config.MAX_RESPONSE_TIME

# 3. 计算字符串字数 / 列表长度
count = len(text)

# 4. 判断某个词有没有出现在一句话里
if "您好" in text:
    score += 5

# 5. 条件分支（从高到低判断）
if score >= 90:
    grade = "优秀"
elif score >= 60:
    grade = "合格"
else:
    grade = "不合格"

# 6. 往列表末尾加一项
issues.append("回复超时")

# 7. 循环遍历列表
for word in config.BAD_KEYWORDS:
    print(word)

# 8. 用字典统计出现次数（超实用！）
grade_counts = {}
grade_counts[grade] = grade_counts.get(grade, 0) + 1

# 9. 四舍五入保留 2 位小数
avg = round(total_score / total, 2)
```

---

## 7. 运行与调试方法

### 运行程序
打开终端（PowerShell），切到项目文件夹并执行：

```powershell
cd "d:\11练习 学习\ai_cs_quality_tracker"
python main.py
```

### 调试小技巧：`print()` 大法
不确定某一步算得对不对时，直接在代码里加一行 `print("当前分数:", score)`，重新运行就能在终端里看到中间过程，确认无误后再删掉这行 `print`。

### 换成你自己的数据
只要准备一个 UTF-8 编码的 CSV 文件（可以用 Excel 另存为 `CSV UTF-8`），保证第一行表头包含这 5 列：

```csv
id,user_question,ai_answer,response_time_sec,user_rating
```

然后修改 `config.py` 里的 `INPUT_FILE_PATH` 指向新文件即可。

---

## 8. 常见报错排查清单

| 报错关键词 | 常见原因 | 怎么修 |
| :--- | :--- | :--- |
| `SyntaxError` | 用了中文标点（如 `“”` `，` `：`）或 `if`/`for` 末尾漏了冒号 `:` | 检查报错行及上一行的标点，全部换成英文符号 |
| `IndentationError` | 代码缩进不整齐（空格数不一致，或混用了 Tab 和空格） | 统一使用 4 个空格缩进 |
| `TypeError: ... 'NoneType'` | `config.py` 里的参数还保持着 `None`，或 CSV 某行数字为空 | 检查 `config.py` 是否都填了值；判断耗时/评分前先写 `if value is not None:` |
| `KeyError: 'xxx'` | 字典里没有这个名字的键（比如拼错了字段名或规则名） | 对照 `config.py` 和第 3 节的字段名检查拼写 |
| `ZeroDivisionError` | 数据列表是空的，导致做除法时分母变成了 0 | 在 `calculate_statistics` 开头加上 `if not evaluated_list: return {}` |

---

## 9. 写完基础版后，还可以怎么升级？

等你能顺利跑出报告后，可以试着给自己加一点小挑战：
1. **分数封顶与保底**：用 `max(0, min(100, score))` 让分数始终保持在 `0 ~ 100` 之间，不会出现负分或超 100 分。
2. **导出 JSON 文件**：把 `config.py` 里的 `OUTPUT_REPORT_PATH` 改成 `"output/report.json"`，运行后看看生成的报告文件。
3. **过滤低分记录**：在统计结果里额外列出“所有不合格的记录 ID”，方便人工复查。
4. **扩充规则**：根据你真实的客服场景，在 CSV 和 `config.py` 里增加新维度（比如“是否包含转人工引导”）。
