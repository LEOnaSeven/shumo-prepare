"""
step8_integer_programming.py
贷款额度优化（混合整数规划）

改进点：
1. 根据企业CRITIC综合得分动态设定贷款上限（而非统一的100万）
2. 优质企业（得分高）可获得更高额度，体现差异化信贷策略
3. 同时保留最低额度限制（MIN_LOAN = 10万）
"""

import pandas as pd
import numpy as np
from pulp import (
    LpMaximize,
    LpProblem,
    LpStatus,
    LpVariable,
    PULP_CBC_CMD,
    lpSum,
    value,
)

from config import MIN_LOAN, TOTAL_BUDGET, get_max_loan

INPUT_PATH = "outputs/candidate_enterprise.xlsx"
OUTPUT_PATH = "outputs/final_enterprise.xlsx"

# ==============================
# 读取数据
# ==============================

df = pd.read_excel(INPUT_PATH)

# ===== 清洗：替换 inf，删除无效行 =====
df = df.replace([np.inf, -np.inf], np.nan)
df = df.dropna(subset=["单位贷款利润", "CRITIC综合得分"])

# ===== 重置索引（关键！） =====
df = df.reset_index(drop=True)

n = len(df)

print("=" * 60)
print("进入贷款额度优化（差异化上限）...")
print("候选企业：", n)
print("银行总资金：", TOTAL_BUDGET, "万元")
print("=" * 60)

if n == 0:
    print("无候选企业，跳过优化。")
    df.to_excel(OUTPUT_PATH, index=False)
    raise SystemExit(0)

# ==============================
# 计算每个企业的差异化贷款上限
# ==============================

df["动态上限"] = df["CRITIC综合得分"].apply(
    lambda s: get_max_loan(s, min_loan=10, max_loan=100)
)

print("✅ 已生成动态上限（基于CRITIC得分）：")
print(df[["企业代号", "CRITIC综合得分", "动态上限"]].head(8))

# ==============================
# 建立优化模型
# ==============================

model = LpProblem("BankLoanAmountOptimization", LpMaximize)

# L_i：贷款额度（连续变量）；x_i：是否放贷（0/1）
L = {
    i: LpVariable(f"L_{i}", lowBound=0, upBound=df.loc[i, "动态上限"])
    for i in range(n)
}

x = {
    i: LpVariable(f"x_{i}", cat="Binary")
    for i in range(n)
}

# ==============================
# 目标函数
# ==============================

model += lpSum(
    df.loc[i, "单位贷款利润"] * L[i]
    for i in range(n)
)

# ==============================
# 约束
# ==============================

# 1. 总资金约束
model += lpSum(L[i] for i in range(n)) <= TOTAL_BUDGET

# 2. 额度上下限
for i in range(n):
    max_loan_i = df.loc[i, "动态上限"]
    model += L[i] <= max_loan_i * x[i]
    model += L[i] >= MIN_LOAN * x[i]

# ==============================
# 求解
# ==============================

model.solve(PULP_CBC_CMD(msg=False))

print("求解状态：", LpStatus[model.status])

# ==============================
# 提取结果
# ==============================

loan_amounts = []
total_profits = []

for i in range(n):
    amount = value(L[i])
    loan_amounts.append(round(amount, 2))
    total_profits.append(
        round(df.loc[i, "单位贷款利润"] * amount, 4)
    )

result = df.copy()
result["贷款额度"] = loan_amounts
result["预期利润"] = total_profits

# 只保留实际放贷的企业（贷款额度 > 0）
result = result[result["贷款额度"] > 0].copy()
result = result.reset_index(drop=True)

result.to_excel(
    OUTPUT_PATH,
    index=False
)

print("=" * 60)
print("额度优化完成！")
print(f"最终放贷企业：{len(result)} 家")
print(f"总贷款金额：{round(result['贷款额度'].sum(), 2)} 万元")
print(f"银行总利润：{round(result['预期利润'].sum(), 2)} 万元")
print("结果保存：", OUTPUT_PATH)
print("=" * 60)

print("\n前10家最终放贷企业：")
print(result[["企业代号", "CRITIC综合得分", "动态上限", "贷款额度", "预期利润"]].head(10))