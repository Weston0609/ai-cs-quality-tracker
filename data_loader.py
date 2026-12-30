"""
基础工具模块（数据读取 & 报告展示/保存）
======================================
这部分是已经写好的基础代码，帮你处理“读文件”和“输出结果”这些繁琐的步骤。
一般情况下你不需要修改这里，直接专注写 config.py 和 analyzer.py 就行。
"""

import csv
import json
import os


def _to_float(value, default=None):
    """把文字安全地转成小数（例如 "1.5" -> 1.5），转换失败则返回默认值。"""
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def _to_int(value, default=None):
    """把文字安全地转成整数（例如 "5" -> 5），转换失败则返回默认值。"""
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def load_records(file_path):
    """
    从 CSV 文件读取 AI 客服的问答记录。

    参数:
        file_path (str): CSV 文件路径

    返回:
        list[dict]: 记录列表，每条记录是一个字典，结构类似：
            {
                "id": "1",
                "user_question": "我的快递怎么还没到？",
                "ai_answer": "您好，请提供订单号，我马上帮您查询。",
                "response_time_sec": 1.2,   # 已自动转为小数 (float)
                "user_rating": 5,           # 已自动转为整数 (int)
            }
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"找不到数据文件: {file_path}")

    records = []
    # 使用 utf-8-sig 编码，可以兼容 Windows Excel 导出的带 BOM 的 CSV 文件
    with open(file_path, mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            record = {
                "id": row.get("id", "").strip(),
                "user_question": row.get("user_question", "").strip(),
                "ai_answer": row.get("ai_answer", "").strip(),
                "response_time_sec": _to_float(row.get("response_time_sec")),
                "user_rating": _to_int(row.get("user_rating")),
            }
            records.append(record)

    return records


def print_report(stats, details=None):
    """
    在终端美化打印统计结果。

    参数:
        stats (dict): 整体统计结果字典（由你的核心代码生成）
        details (list[dict], 可选): 每条问答的评估明细列表
    """
    print("\n" + "=" * 50)
    print("        AI 客服回答质量统计报告")
    print("=" * 50)

    if not stats:
        print("（暂无整体统计数据）")
    else:
        for key, value in stats.items():
            print(f"  {key}: {value}")

    if details:
        print("\n" + "-" * 50)
        print(f"单条明细（共 {len(details)} 条）：")
        print("-" * 50)
        for item in details:
            print(f"  {item}")

    print("=" * 50 + "\n")


def save_report(stats, details, output_path):
    """
    把统计报告保存为 JSON 文件。

    参数:
        stats (dict): 整体统计结果
        details (list[dict]): 单条明细列表
        output_path (str): 保存路径，例如 "output/report.json"
    """
    if not output_path:
        return

    folder = os.path.dirname(output_path)
    if folder:
        os.makedirs(folder, exist_ok=True)

    report_data = {
        "summary": stats,
        "details": details,
    }

    with open(output_path, mode="w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)

    print(f"报告已保存到: {output_path}")
