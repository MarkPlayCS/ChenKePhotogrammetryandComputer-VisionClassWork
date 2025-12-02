import numpy as np

print("=" * 60)
print("作业1: 3×3矩阵逆矩阵计算")
print("=" * 60)

# 定义测试矩阵
print("1. 定义3×3测试矩阵A")
A = np.array([
    [1, 2, 3],
    [0, 1, 4],
    [5, 6, 0]
])
print("矩阵A:")
print(A)

# 计算行列式
print("\n2. 计算矩阵行列式")
det_A = np.linalg.det(A)
print(f"行列式 |A| = {det_A:.6f}")

# 检查矩阵是否可逆
if np.isclose(det_A, 0):
    print("矩阵A不可逆（行列式为0）")
else:
    print("矩阵A可逆（行列式不为0）")
    
    # 使用numpy计算逆矩阵
    print("\n3. 使用numpy计算逆矩阵")
    A_inv_np = np.linalg.inv(A)
    print("numpy计算的逆矩阵 A⁻¹:")
    print(A_inv_np)
    
    # 手动计算逆矩阵（使用伴随矩阵方法）
    print("\n4. 手动计算逆矩阵（伴随矩阵方法）")
    
    # 计算伴随矩阵
    # 计算代数余子式矩阵
    def minor(A, i, j):
        # 去掉第i行和第j列
        return A[np.array(list(range(i))+list(range(i+1,3)))[:, np.newaxis], 
                np.array(list(range(j))+list(range(j+1,3)))]
    
    # 计算代数余子式矩阵
    C = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            C[i, j] = ((-1) ** (i + j)) * np.linalg.det(minor(A, i, j))
    
    # 伴随矩阵 = 代数余子式矩阵的转置
    adj_A = C.T
    
    # 逆矩阵 = 伴随矩阵 / 行列式
    A_inv_manual = adj_A / det_A
    
    print("手动计算的逆矩阵 A⁻¹:")
    print(A_inv_manual)
    
    # 验证逆矩阵
    print("\n5. 验证逆矩阵")
    # 验证 A * A⁻¹ = I
    identity_check_np = np.dot(A, A_inv_np)
    identity_check_manual = np.dot(A, A_inv_manual)
    
    print("验证 A * A⁻¹ (numpy) = I:")
    print(identity_check_np)
    
    print("验证 A * A⁻¹ (手动) = I:")
    print(identity_check_manual)
    
    # 检查误差
    print("\n6. 误差分析")
    np_error = np.linalg.norm(identity_check_np - np.eye(3))
    manual_error = np.linalg.norm(identity_check_manual - np.eye(3))
    
    print(f"numpy逆矩阵验证误差: {np_error:.10f}")
    print(f"手动逆矩阵验证误差: {manual_error:.10f}")
    print(f"误差是否在可接受范围内: {np.allclose(identity_check_manual, np.eye(3), atol=1e-10)}")
    
    # 特殊矩阵测试
    print("\n7. 特殊矩阵测试")
    
    # 对角矩阵
    print("\n7.1 对角矩阵测试")
    D = np.diag([2, 3, 4])
    print("对角矩阵 D:")
    print(D)
    
    D_inv_np = np.linalg.inv(D)
    D_inv_manual = np.diag([1/2, 1/3, 1/4])  # 对角矩阵的逆矩阵是对角线元素的倒数
    
    print("numpy计算的逆矩阵 D⁻¹:")
    print(D_inv_np)
    print("手动计算的逆矩阵 D⁻¹ (对角线元素倒数):")
    print(D_inv_manual)
    
    # 正交矩阵
    print("\n7.2 正交矩阵测试")
    # 创建一个简单的正交矩阵（旋转矩阵是正交矩阵）
    theta = np.pi/4  # 45度
    R = np.array([
        [np.cos(theta), -np.sin(theta), 0],
        [np.sin(theta), np.cos(theta), 0],
        [0, 0, 1]
    ])
    print("正交矩阵 R (旋转矩阵):")
    print(R)
    
    R_inv_np = np.linalg.inv(R)
    R_inv_manual = R.T  # 正交矩阵的逆等于其转置
    
    print("numpy计算的逆矩阵 R⁻¹:")
    print(R_inv_np)
    print("手动计算的逆矩阵 R⁻¹ (转置):")
    print(R_inv_manual)
    
    # 验证正交矩阵性质
    print("\n验证正交矩阵性质 R^T * R = I:")
    print(np.dot(R.T, R))
    
print("\n" + "=" * 60)
print("作业1完成")
print("=" * 60)