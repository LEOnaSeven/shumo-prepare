"""
Step7：RAROC风险筛选

功能：
1. 根据RAROC自动计算准入阈值
2. 剔除单位贷款利润<=0企业
3. 剔除RAROC低于中位数企业
4. 输出候选企业
"""

import numpy as np
import pandas as pd

# ===============================
# 文件路径
# ===============================

INPUT_PATH = "outputs/grid_search_result.xlsx"
OUTPUT_PATH = "outputs/candidate_enterprise.xlsx"

# ===============================
# 读取数据
# ===============================

df = pd.read_excel(INPUT_PATH)

# 去除异常RAROC
raroc_vals = df["RAROC"].replace([np.inf, -np.inf], np.nan).dropna()

if len(raroc_vals) == 0:
    print("警告：无有效RAROC值，使用默认阈值0")
    RAROC_THRESHOLD = 0
else:
    RAROC_THRESHOLD = raroc_vals.median()

print("=" * 60)
print(f"RAROC自动阈值：{RAROC_THRESHOLD:.4f}")
print("=" * 60)

# ===============================
# 风险筛选（无评级依赖）
# ===============================

decision = []
reason = []

for _, row in df.iterrows():

    # 单位利润为负
    if row["单位贷款利润"] <= 0:
        decision.append("拒贷")
        reason.append("单位贷款利润<=0")
        continue

    # RAROC不足
    if row["RAROC"] < RAROC_THRESHOLD:
        decision.append("拒贷")
        reason.append("RAROC低于中位数")
        continue

    decision.append("准入")
    reason.append("满足条件")

df["是否准入"] = decision
df["筛选原因"] = reason

candidate = df[df["是否准入"] == "准入"]

candidate.to_excel(
    OUTPUT_PATH,
    index=False
)

print("=" * 60)
print("RAROC筛选完成！")
print("候选企业数量：", len(candidate))
print("结果保存：", OUTPUT_PATH)
print("=" * 60)