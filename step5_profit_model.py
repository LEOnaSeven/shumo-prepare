"""
Step5：利润模型

功能：
1. 加载客户流失率模型
2. 根据利率预测客户流失率
3. 建立银行利润函数（支持任意贷款额度）
4. 提供单位贷款利润（每1万元）

作者：刘琪
"""

import os
import joblib
import numpy as np

from config import FUND_COST, LGD

# ============================
# 加载三个客户流失率模型
# ============================

MODEL_DIR = "models"

# 确保模型文件存在，若缺失则给出提示
if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR, exist_ok=True)
    print(f"⚠️ 模型目录 '{MODEL_DIR}' 不存在，已创建。请先运行 step4 生成流失率模型。")

loss_models = {}
for rating in ["A", "B", "C"]:
    model_path = os.path.join(MODEL_DIR, f"信誉评级{rating}.pkl")
    if os.path.exists(model_path):
        loss_models[rating] = joblib.load(model_path)
    else:
        print(f"⚠️ 未找到模型文件：{model_path}，将使用默认流失率0.2")
        # 使用一个默认模型（假设流失率恒为0.2）
        loss_models[rating] = None

def predict_loss_rate(rate, credit):
    """
    Parameters
    ----------
    rate : float
        年利率（0.04~0.15）

    credit : str
        企业信誉评级(A/B/C)

    Returns
    -------
    float
        客户流失率
    """
    if credit not in loss_models:
        return 0.2  # 默认流失率

    model = loss_models[credit]
    if model is None:
        return 0.2

    # sklearn Pipeline 必须使用 predict()
    loss_rate = model.predict(np.array([[rate]]))[0]
    # 保证范围在[0,1]
    loss_rate = np.clip(loss_rate, 0, 1)
    return float(loss_rate)

# ============================
# 利润模型
# ============================

def profit(rate, loan, pd_default, credit):
    """
    Parameters
    ----------
    rate : float
        年利率
    loan : float
        贷款额度（万元）
    pd_default : float
        企业违约概率(PD)
    credit : str
        企业信誉评级

    Returns
    -------
    float
        银行预期利润（万元）
    """
    # 客户流失率
    loss_rate = predict_loss_rate(rate, credit)

    # 利息收入
    interest_income = loan * rate

    # 预期违约损失
    expected_loss = loan * pd_default * LGD

    # 银行资金成本
    funding_cost = loan * FUND_COST

    # 最终利润（利润与贷款额度线性相关）
    profit_value = (
        1 - loss_rate
    ) * (
        interest_income
        - expected_loss
        - funding_cost
    )

    return float(profit_value)


def profit_per_unit_loan(rate, pd_default, credit):
    """
    每1万元贷款带来的预期利润（万元/万元）

    用于 Step8 线性规划目标函数系数。
    """
    return profit(rate, 1.0, pd_default, credit)


def raroc(rate, loan, pd_default, credit):
    """
    风险调整资本收益率(RAROC)

    注：RAROC 与贷款额度无关（分子分母同比例缩放）。
    """
    expected_profit = profit(rate, loan, pd_default, credit)
    expected_loss = loan * pd_default * LGD

    if expected_loss <= 1e-8:
        return np.inf

    return expected_profit / expected_loss


# ============================
# 测试
# ============================

if __name__ == "__main__":

    p = profit(
        rate=0.08,
        loan=50,
        pd_default=0.12,
        credit="A"
    )

    p_unit = profit_per_unit_loan(
        rate=0.08,
        pd_default=0.12,
        credit="A"
    )

    r = raroc(
        rate=0.08,
        loan=1,
        pd_default=0.12,
        credit="A"
    )

    print("=" * 50)
    print("50万贷款利润：", round(p, 4))
    print("单位贷款利润：", round(p_unit, 4))
    print("RAROC：", round(r, 4))
    print("线性性验证：", round(p_unit * 50, 4), "≈", round(p, 4))