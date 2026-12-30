"""
核心分析模块（需要你自己编写！）
==============================
这里的函数框架已经搭好，核心逻辑全部留空。
你可以先在 config.py 里填好参数，再按下面每个函数里的 TODO 提示一步步写代码。
"""

import config


def evaluate_single_reply(record):


    """
    【核心函数 1】评估“单条”AI 客服回答的质量。

    输入参数:
        record (dict): 一条客服记录，包含以下字段：
            - record["id"]                -> 记录编号 (str)
            - record["user_question"]     -> 用户提问 (str)
            - record["ai_answer"]         -> AI 回答内容 (str)
            - record["response_time_sec"] -> 响应耗时，单位秒 (float 或 None)
            - record["user_rating"]       -> 用户评分 1~5 (int 或 None)

    建议返回格式 (dict):
        {
            "id": record["id"],
            "score": ...,      # 这条回答的得分
            "passed": ...,     # 是否合格 (True / False)
            "grade": ...,      # 等级，例如 "优秀" / "合格" / "不合格"
            "issues": [...],   # 发现的问题列表，例如 ["回复超时", "字数太少"]
        }
    """
    # TODO: 请在这里编写单条回答的评分与质检逻辑
    # 思考步骤提示：
    # 1. 从 record 中取出回答文本、耗时、用户评分等数据
    # 2. 初始化一个初始分数（可以从 config.SCORE_RULES 读取）和一个空的 issues = [] 列表
    # 3. 逐项检查（用 if 判断）：
    #    - 回答字数是否符合 config.MIN_ANSWER_LENGTH / config.MAX_ANSWER_LENGTH？
    #    - 响应时间是否超过 config.MAX_RESPONSE_TIME？
    #    - 回答里有没有包含 config.POLITE_KEYWORDS（礼貌词）或 config.BAD_KEYWORDS（违规词）？
    #    - 用户评分 user_rating 要不要参与加减分？
    # 4. 根据最终分数和 config.PASS_SCORE，判断是否合格（True/False）
    # 5. 根据 config.GRADE_THRESHOLDS，判断属于哪个等级
    # 6. 把结果整理成字典 return 出去
    answers = record["ai_answer"]             # 模型回复的答案
    response_time_sec = record["response_time_sec"]   #回复时间
    rating = record["user_rating"]              # 用户评分

    score = config.SCORE_RULES["初始分"]
    issues = []

    if response_time_sec is not None and response_time_sec >= config.MAX_RESPONSE_TIME:
        score = score - config.SCORE_RULES["超时扣分"]
        issues.append("回复超时")

    if len(answers) < config.MIN_ANSWER_LENGTH:
        score = score - config.SCORE_RULES["过短扣分"]
        issues.append("字数太少")

    if len(answers) > config.MAX_ANSWER_LENGTH:
        score = score - config.SCORE_RULES["过长扣分"]
        issues.append("字数太多")

    for word in config.BAD_KEYWORDS:
        if word in answers:
            score = score - config.SCORE_RULES["违规词扣分"]
            issues.append(f"含违规词: {word}")

    for word in config.POLITE_KEYWORDS:
        if word in answers:
            score = score + config.SCORE_RULES["礼貌词加分"]
    score = max(0, min(100, score))

    passed = score >= config.PASS_SCORE

    if score >= config.GRADE_THRESHOLDS["优秀"]:
        grade = "优秀"
    elif score >= config.GRADE_THRESHOLDS["良好"]:
        grade = "良好"
    elif score >= config.GRADE_THRESHOLDS["合格"]:
        grade = "合格"
    else:
        grade = "不合格"
    return {
        "id": record["id"],
        "score": score,
        "passed": passed,
        "grade": grade,
        "issues": issues
    }


def calculate_statistics(evaluated_list):
    """
    【核心函数 2】汇总“所有”回答的评估结果，计算整体统计指标。

    输入参数:
        evaluated_list (list[dict]): 由 evaluate_single_reply 返回的结果组成的列表

    建议返回格式 (dict):
        {
            "总对话数": ...,
            "平均分": ...,
            "合格率": ...,
            "各等级数量": ...,
            "高频问题统计": ...,
        }
    """
    # TODO: 请在这里编写整体统计逻辑
    # 思考步骤提示：
    # 1. 先处理边界情况：如果 evaluated_list 是空的，直接返回空字典或默认提示（避免除以 0 报错！）
    # 2. 计算总条数：len(evaluated_list)
    # 3. 遍历 evaluated_list，累计总分、合格条数、各等级出现次数、各类问题出现次数
    # 4. 计算平均分（总分 / 总条数）和合格率（合格数 / 总条数 * 100%）
    # 5. 把统计结果装进一个字典 return 出去
    if not evaluated_list:
        return {}

    total = len(evaluated_list)
    total_score = 0
    passed_score = 0
    grade_counts = {}
    issue_counts = {}
    failed_ids = []


    for itm in evaluated_list:
         total_score = total_score + itm["score"]

         if itm["passed"]:
             passed_score = passed_score + 1

         if not itm["passed"]:
             failed_ids.append(itm["id"])

         grade = itm["grade"]
         grade_counts[grade] = grade_counts.get(grade, 0) + 1

         for issue in itm["issues"]:
             issue_counts[issue] = issue_counts.get(issue, 0) + 1

    avg = round(total_score / total, 2)
    pass_rate = round(passed_score / total * 100,2)

    return {
        "总对话数": total,
        "平均分": avg,
        "合格率": pass_rate,
        "各等级数量": grade_counts,
        "高频问题统计": issue_counts,
        "不合格记录ID": failed_ids,
    }

def run_analysis(records):
    """
    【核心入口】把上面两个函数串联起来。

    输入参数:
        records (list[dict]): 从 CSV 读取到的全部原始记录

    返回格式:
        tuple: (stats, details)
            - stats (dict): 整体统计结果（来自 calculate_statistics）
            - details (list[dict]): 每条记录的评估明细（来自 evaluate_single_reply）
    """
    # TODO: 请在这里串联上面两个函数
    # 思考步骤提示：
    # 1. 创建一个空列表 details = []
    # 2. 用 for 循环遍历 records 里的每一条 record：
    #       调用 evaluate_single_reply(record)，把返回值用 append() 加入 details
    # 3. 调用 calculate_statistics(details) 得到整体统计 stats
    # 4. 返回 stats, details
    details = []
    for record in records:
        result = evaluate_single_reply(record)
        details.append(result)

    stats = calculate_statistics(details)
    return stats, details
