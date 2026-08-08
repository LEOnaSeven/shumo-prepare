"""
Step4：客户流失率模型

作用：
1. 读取附件3
2. 分别拟合A/B/C信誉评级客户流失率曲线
3. 自动比较二次、三次、多项式拟合效果
4. 保存最佳模型
5. 绘制拟合曲线
"""

import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 中文字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei"]

# 负号正常显示
plt.rcParams["axes.unicode_minus"] = False

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score

# =====================================================
# 文件路径
# =====================================================

INPUT_PATH = "data/interest_loss.xlsx"

OUTPUT_DIR = "outputs"

MODEL_DIR = "models"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(MODEL_DIR, exist_ok=True)

# =====================================================
# 读取数据
# =====================================================

df = pd.read_excel(INPUT_PATH)

df.columns = df.columns.str.strip()

rate = df["贷款年利率"].values.reshape(-1, 1)

ratings = [
    "信誉评级A",
    "信誉评级B",
    "信誉评级C"
]

# =====================================================
# 开始拟合
# =====================================================

for rating in ratings:

    print("=" * 50)
    print(f"开始拟合 {rating}")

    y = df[rating].values

    best_model = None
    best_degree = None
    best_r2 = -999

    # 比较二次、三次、四次
    for degree in [2, 3, 4]:

        model = Pipeline([
            ("poly", PolynomialFeatures(degree)),
            ("linear", LinearRegression())
        ])

        model.fit(rate, y)

        pred = model.predict(rate)

        r2 = r2_score(y, pred)

        print(f"Degree={degree}   R²={r2:.6f}")

        if r2 > best_r2:

            best_r2 = r2
            best_degree = degree
            best_model = model

    print(f"最佳模型：{best_degree} 次")
    print(f"R²={best_r2:.6f}")

    # ===========================
    # 保存模型
    # ===========================

    model_path = os.path.join(
        MODEL_DIR,
        f"{rating}.pkl"
    )

    joblib.dump(best_model, model_path)

    # ===========================
    # 绘图
    # ===========================

    x = np.linspace(
        rate.min(),
        rate.max(),
        300
    ).reshape(-1, 1)

    y_pred = best_model.predict(x)

    plt.figure(figsize=(8, 5))

    plt.scatter(rate, y, label="Original")

    plt.plot(
        x,
        y_pred,
        linewidth=2,
        label=f"Degree {best_degree}"
    )

    plt.xlabel("Interest Rate")
    plt.ylabel("Customer Loss Rate")
    plt.title(rating)

    plt.grid(True)
    plt.legend()

    plt.savefig(
        os.path.join(
            OUTPUT_DIR,
            f"{rating}.png"
        ),
        dpi=300
    )

    plt.close()

print("=" * 60)
print("全部拟合完成！")
print("=" * 60)