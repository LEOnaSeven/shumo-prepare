"""
step3_sigmoid.py
==========================
根据CRITIC综合得分计算企业违约概率(PD)
并自动分配信誉评级（A/B/C/D）

输入：
data/enterprise_info.xlsx

输出：
outputs/enterprise_PD.xlsx
"""

import os
import numpy as np
import pandas as pd

# ==========================
# 文件路径
# ==========================

INPUT_PATH = "data/enterprise_info.xlsx"

OUTPUT_DIR = "outputs"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "enterprise_PD.xlsx")

os.makedirs(OUTPUT_DIR, exist_ok=True)

# ==========================
# 读取数据
# ==========================

df = pd.read_excel(INPUT_PATH)

df.columns = df.columns.str.strip()

# ==========================
# 如果缺少“企业名称”，则用“企业代号”填充
# ==========================

if "企业名称" not in df.columns and "企业代号" in df.columns:
    df["企业名称"] = df["企业代号"]
    print("⚠️ 未找到'企业名称'列，已使用'企业代号'填充。")

# ==========================
# 检查必需字段（仅三个）
# ==========================

required_columns = [
    "企业代号",
    "企业名称",
    "CRITIC综合得分"
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    raise ValueError(f"缺少字段：{missing}")

# ==========================
# 自动分配信誉评级（基于CRITIC综合得分分位数）
# ==========================

score = df["CRITIC综合得分"]
thresholds = score.quantile([0.25, 0.5, 0.75]).values

def assign_rating(s):
    if s >= thresholds[2]:   # top 25%
        return "A"
    elif s >= thresholds[1]: # 25%~50%
        return "B"
    elif s >= thresholds[0]: # 50%~75%
        return "C"
    else:
        return "D"

df["信誉评级"] = score.apply(assign_rating)
print("✅ 已自动分配信誉评级（基于CRITIC综合得分的四分位数）")

# ==========================
# Min-Max标准化
# ==========================

score_norm = (score - score.min()) / (score.max() - score.min())

# ==========================
# Sigmoid映射（得分越高，风险越低）
# ==========================

k = 8
pd_default = 1 / (1 + np.exp(k * (score_norm - 0.5)))
df["违约概率PD"] = pd_default

# ==========================
# 输出（保留所有原始列，新增“信誉评级”和“违约概率PD”）
# ==========================

df.to_excel(
    OUTPUT_PATH,
    index=False
)

print("=" * 50)
print("违约概率计算完成！")
print("=" * 50)

print(df[
    [
        "企业代号",
        "CRITIC综合得分",
        "信誉评级",
        "违约概率PD"
    ]
].head())

print()
print(f"结果已保存：{OUTPUT_PATH}")