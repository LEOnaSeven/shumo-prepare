"""
Step6：利率搜索

对每家企业只搜索最优利率，输出单位贷款利润。
贷款额度留待 Step8 统一优化。
"""

import numpy as np
import pandas as pd

from config import MIN_RATE, MAX_RATE, RATE_STEP
from step5_profit_model import profit_per_unit_loan, raroc

# ===========================
# 数据
# ===========================

INPUT_PATH = "outputs/enterprise_PD.xlsx"
OUTPUT_PATH = "outputs/grid_search_result.xlsx"

enterprise = pd.read_excel(INPUT_PATH)

# ===========================
# 搜索空间（仅利率）
# ===========================

rate_list = np.arange(
    MIN_RATE,
    MAX_RATE + RATE_STEP,
    RATE_STEP
)

# ===========================
# 搜索
# ===========================

result = []

print("=" * 60)
print("开始利率搜索（方案二：额度由 Step8 优化）...")
print("=" * 60)

for _, row in enterprise.iterrows():

    code = row["企业代号"]
    name = row["企业名称"]
    credit = row["信誉评级"]
    pd_default = row["违约概率PD"]
    critic_score = row["CRITIC综合得分"]   # 读取该列（新增）

    # D级企业直接拒绝
    if credit == "D":

        result.append({
            "企业代号": code,
            "企业名称": name,
            "信誉评级": credit,
            "违约概率PD": pd_default,
            "CRITIC综合得分": critic_score,   # 保存
            "最佳利率": np.nan,
            "单位贷款利润": np.nan,
            "RAROC": np.nan,
            "是否准入": "否"
        })

        continue

    best_profit_unit = -1e20
    best_rate = None
    best_raroc = None

    for rate in rate_list:

        p_unit = profit_per_unit_loan(
            rate,
            pd_default,
            credit
        )

        if p_unit > best_profit_unit:

            best_profit_unit = p_unit
            best_rate = rate

            best_raroc = raroc(
                rate,
                1.0,
                pd_default,
                credit
            )

    result.append({

        "企业代号": code,
        "企业名称": name,
        "信誉评级": credit,
        "违约概率PD": round(pd_default, 4),
        "CRITIC综合得分": round(critic_score, 6),   # 保存
        "最佳利率": round(best_rate, 4),
        "单位贷款利润": round(best_profit_unit, 4),
        "RAROC": round(best_raroc, 4),
        "是否准入": "待判断"

    })

print("=" * 60)
print("利率搜索完成")
print("=" * 60)

result = pd.DataFrame(result)

result.to_excel(
    OUTPUT_PATH,
    index=False
)

print(result.head())