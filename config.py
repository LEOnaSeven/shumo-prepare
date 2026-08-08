"""
config.py
模型参数
"""

# 银行资金成本率
FUND_COST = 0.03

# 违约损失率
LGD = 0.50

# 最小贷款额度（万元）
MIN_LOAN = 10

# 最大贷款额度（万元）——注意：已删除原来的 MAX_LOAN = 100，改为动态函数
# 利率上下限
MIN_RATE = 0.04
MAX_RATE = 0.15

# 网格搜索步长
RATE_STEP = 0.005
LOAN_STEP = 5

# 银行总放贷资金（万元）
TOTAL_BUDGET = 10000


# ============================================
# 新增：根据企业CRITIC综合得分动态计算贷款上限
# ============================================

def get_max_loan(critic_score, min_loan=10, max_loan=100, p_min=0.25, p_max=0.95):
    """
    根据企业CRITIC综合得分（0~1之间）计算差异化贷款上限。

    参数:
        critic_score : float  企业的CRITIC综合得分（已归一化到0~1）
        min_loan      : int   最小上限（即得分最低企业对应的上限）
        max_loan      : int   最大上限（即得分最高企业对应的上限）
        p_min         : float 映射下限，保证最低得分也至少有p_min的比例
        p_max         : float 映射上限，最高得分对应p_max的比例

    返回:
        float : 该企业可获得的最高贷款额度（万元）
    """
    # 将得分映射到 [p_min, p_max] 区间，避免极低得分企业也被迫给钱
    p = p_min + (p_max - p_min) * critic_score
    # 映射到 [min_loan, max_loan]
    return min_loan + (max_loan - min_loan) * p