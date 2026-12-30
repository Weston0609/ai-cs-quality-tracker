"""
主程序入口
==========
运行方式：在终端里输入 python main.py
它会自动按顺序执行：读取数据 -> 调用你的核心代码 -> 打印/保存报告
"""

import config
from data_loader import load_records, print_report, save_report
from analyzer import run_analysis


def main():
    print("正在启动 AI 客服回答质量统计器...")

    # 第 1 步：读取数据
    try:
        records = load_records(config.INPUT_FILE_PATH)
    except FileNotFoundError as e:
        print(f"[错误] {e}")
        print("请检查 config.py 中的 INPUT_FILE_PATH 是否填写正确。")
        return

    print(f"成功读取 {len(records)} 条客服记录。")
    if records:
        print(f"第 1 条数据预览: {records[0]}")

    # 第 2 步：调用你的核心分析代码
    try:
        stats, details = run_analysis(records)
    except NotImplementedError as e:
        print("\n[提示] 框架运行正常，但核心代码还没有写完：")
        print(f"  -> {e}")
        print("请先设置 config.py 的参数，再去完成 analyzer.py 中的 TODO 吧！")
        return

    # 第 3 步：打印统计报告
    print_report(stats, details)

    # 第 4 步：如果设置了输出路径，就保存成文件
    if config.OUTPUT_REPORT_PATH:
        save_report(stats, details, config.OUTPUT_REPORT_PATH)


if __name__ == "__main__":
    main()
