"""
Step9：输出统计结果
"""

import pandas as pd

from config import TOTAL_BUDGET

INPUT_PATH = "outputs/final_enterprise.xlsx"
OUTPUT_PATH = "outputs/最终贷款方案.xlsx"

df = pd.read_excel(INPUT_PATH)

total_loan = df["贷款额度"].sum()
total_profit = df["预期利润"].sum()
fund_utilization = total_loan / TOTAL_BUDGET if TOTAL_BUDGET > 0 else 0

print("=" * 60)
print("最终贷款方案统计")
print("=" * 60)
print("最终放贷企业数：", len(df))
print("总贷款金额(万元)：", round(total_loan, 2))
print("平均贷款利率：", round(df["最佳利率"].mean(), 4))
print("银行总利润(万元)：", round(total_profit, 2))
print("平均RAROC：", round(df["RAROC"].mean(), 4))
print("平均违约概率：", round(df["违约概率PD"].mean(), 4))
print("资金利用率：", round(fund_utilization * 100, 2), "%")
print("=" * 60)

df.to_excel(OUTPUT_PATH, index=False)

print("最终方案已保存：", OUTPUT_PATH)