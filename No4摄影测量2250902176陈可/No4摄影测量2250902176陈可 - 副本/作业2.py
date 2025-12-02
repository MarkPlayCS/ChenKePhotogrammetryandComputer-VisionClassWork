import numpy as np

print("=" * 70)
print("作业2：本质矩阵验证")
print("=" * 70)

def create_rotation_matrix(axis, angle_degrees):
    """
    创建旋转矩阵
    参数:
        axis: 旋转轴 ('x', 'y' 或 'z')
        angle_degrees: 旋转角度（度）
    返回:
        3x3旋转矩阵
    """
    angle_rad = np.radians(angle_degrees)
    
    if axis == 'x':
        R = np.array([
            [1, 0, 0],
            [0, np.cos(angle_rad), -np.sin(angle_rad)],
            [0, np.sin(angle_rad), np.cos(angle_rad)]
        ])
    elif axis == 'y':
        R = np.array([
            [np.cos(angle_rad), 0, np.sin(angle_rad)],
            [0, 1, 0],
            [-np.sin(angle_rad), 0, np.cos(angle_rad)]
        ])
    elif axis == 'z':
        R = np.array([
            [np.cos(angle_rad), -np.sin(angle_rad), 0],
            [np.sin(angle_rad), np.cos(angle_rad), 0],
            [0, 0, 1]
        ])
    else:
        raise ValueError("轴必须是 'x', 'y' 或 'z'")
    
    return R

def skew_symmetric_matrix(v):
    """
    创建向量v的反对称矩阵 [T]×
    参数:
        v: 3维向量 [tx, ty, tz]
    返回:
        3x3反对称矩阵
    """
    return np.array([
        [0, -v[2], v[1]],
        [v[2], 0, -v[0]],
        [-v[1], v[0], 0]
    ])

def verify_rotation_matrix(R):
    """
    验证矩阵是否为有效的旋转矩阵
    参数:
        R: 待验证的3x3矩阵
    返回:
        bool: 是否为旋转矩阵
    """
    # 检查正交性: R^T * R = I
    ortho_check = np.dot(R.T, R)
    is_orthogonal = np.allclose(ortho_check, np.eye(3), atol=1e-10)
    
    # 检查行列式是否为1
    det_check = np.linalg.det(R)
    is_det_one = np.isclose(det_check, 1.0, atol=1e-10)
    
    print(f"  正交性检查 (R^T * R ≈ I): {is_orthogonal}")
    print(f"  行列式检查 (det(R) = 1): {is_det_one}, 实际值: {det_check:.6f}")
    
    return is_orthogonal and is_det_one

def recover_pose_from_E(E):
    """
    从本质矩阵E恢复姿态R和位置T
    参数:
        E: 3x3本质矩阵
    返回:
        R_candidates: 旋转矩阵候选列表
        T_candidates: 平移向量候选列表
    """
    # 对E进行SVD分解
    U, S, Vt = np.linalg.svd(E)
    
    # 确保det(U) > 0 和 det(V) > 0
    if np.linalg.det(U) < 0:
        U = -U
    if np.linalg.det(Vt.T) < 0:
        Vt = -Vt
    
    # 定义D矩阵
    D = np.array([
        [0, 1, 0],
        [-1, 0, 0],
        [0, 0, 1]
    ])
    
    # 计算两个可能的旋转矩阵
    R1 = np.dot(U, np.dot(D, Vt))
    R2 = np.dot(U, np.dot(D.T, Vt))
    
    # 计算平移向量（有两个可能的方向）
    T = U[:, 2]  # 取U的第三列
    
    # 确保旋转矩阵的行列式为1
    if np.linalg.det(R1) < 0:
        R1 = -R1
    if np.linalg.det(R2) < 0:
        R2 = -R2
    
    return [R1, R2], [T, -T]

def verify_essential_matrix_theorem():
    """
    主函数：验证本质矩阵定理
    """
    # 1. 模拟旋转矩阵R
    print("\n1. 模拟旋转矩阵R")
    print("-" * 40)
    
    # 创建绕z轴旋转30度的旋转矩阵
    R_simulated = create_rotation_matrix('z', 30)
    print("模拟的旋转矩阵R (绕Z轴旋转30°):")
    print(R_simulated)
    
    # 验证R是否为有效的旋转矩阵
    print("\n验证R是否为旋转矩阵:")
    is_valid_rotation = verify_rotation_matrix(R_simulated)
    
    if not is_valid_rotation:
        print("警告：模拟的R不是有效的旋转矩阵！")
        return False
    
    # 2. 模拟平移向量T
    print("\n2. 模拟平移向量T")
    print("-" * 40)
    T_simulated = np.array([0.3, 0.5, 0.8])  # 自定义平移向量
    print("模拟的平移向量T:", T_simulated)
    
    # 3. 计算反对称矩阵[T]×
    print("\n3. 计算反对称矩阵[T]×")
    print("-" * 40)
    T_skew = skew_symmetric_matrix(T_simulated)
    print("反对称矩阵[T]×:")
    print(T_skew)
    
    # 4. 计算本质矩阵E = [T]× * R
    print("\n4. 计算本质矩阵E = [T]× * R")
    print("-" * 40)
    E_simulated = np.dot(T_skew, R_simulated)
    print("模拟的本质矩阵E:")
    print(E_simulated)
    
    # 验证本质矩阵的性质：秩为2
    rank_E = np.linalg.matrix_rank(E_simulated)
    print(f"本质矩阵E的秩: {rank_E} (应为2)")
    
    # 5. 对E进行SVD分解
    print("\n5. 对E进行SVD分解")
    print("-" * 40)
    U, S, Vt = np.linalg.svd(E_simulated)
    print("U矩阵:")
    print(U)
    print("\n奇异值S:", S)
    print("V^T矩阵:")
    print(Vt)
    
    # 验证奇异值性质：应为[σ, σ, 0]形式
    print(f"\n奇异值比例: {S[0]:.6f}, {S[1]:.6f}, {S[2]:.6f}")
    print(f"前两个奇异值是否近似相等: {np.isclose(S[0], S[1], atol=1e-5)}")
    print(f"第三个奇异值是否接近0: {np.isclose(S[2], 0, atol=1e-5)}")
    
    # 6. 从E恢复姿态参数
    print("\n6. 从E恢复姿态参数")
    print("-" * 40)
    R_candidates, T_candidates = recover_pose_from_E(E_simulated)
    
    print("恢复的旋转矩阵候选:")
    for i, R_candidate in enumerate(R_candidates):
        print(f"R{i+1}:")
        print(R_candidate)
        print(f"  验证R{i+1}是否为旋转矩阵:")
        verify_rotation_matrix(R_candidate)
        print()
    
    print("恢复的平移向量候选:")
    for i, T_candidate in enumerate(T_candidates):
        print(f"T{i+1}: {T_candidate}")
    
    # 7. 验证恢复结果
    print("\n7. 验证恢复结果")
    print("-" * 40)
    
    # 找到与模拟值最接近的R和T组合
    best_R_idx = 0
    best_T_idx = 0
    min_total_error = float('inf')
    
    for i, R_candidate in enumerate(R_candidates):
        for j, T_candidate in enumerate(T_candidates):
            # 计算旋转矩阵误差
            R_error = np.linalg.norm(R_candidate - R_simulated)
            
            # 由于平移向量的尺度不确定性，比较方向（单位向量）
            T_simulated_norm = T_simulated / np.linalg.norm(T_simulated)
            T_candidate_norm = T_candidate / np.linalg.norm(T_candidate)
            T_direction_error = np.linalg.norm(T_simulated_norm - T_candidate_norm)
            
            print(f"候选组合 R{i+1}+T{j+1}:")
            print(f"  旋转矩阵误差: {R_error:.6f}")
            print(f"  平移向量方向误差: {T_direction_error:.6f}")
            
            # 使用综合误差来选择最佳匹配，优先考虑旋转矩阵误差
            total_error = R_error + T_direction_error
            if total_error < min_total_error:
                min_total_error = total_error
                min_R_error = R_error
                min_T_direction_error = T_direction_error
                best_R_idx = i
                best_T_idx = j
    
    best_R = R_candidates[best_R_idx]
    best_T = T_candidates[best_T_idx]
    
    print(f"\n最佳匹配: R{best_R_idx+1}+T{best_T_idx+1}")
    print(f"最小旋转矩阵误差: {min_R_error:.6f}")
    print(f"最小平移向量方向误差: {min_T_direction_error:.6f}")
    
    # 8. 验证本质矩阵约束
    print("\n8. 验证本质矩阵约束")
    print("-" * 40)
    
    # 创建测试点
    point_3d = np.array([1.0, 2.0, 5.0])  # 三维空间点
    
    # 计算在左右相机中的归一化坐标
    # 左相机（原点）
    x1 = point_3d / point_3d[2]  # 归一化坐标 [u, v, 1]
    
    # 右相机（应用模拟的R和T）
    point_3d_right = np.dot(R_simulated, point_3d) + T_simulated
    x2 = point_3d_right / point_3d_right[2]  # 归一化坐标 [u', v', 1]
    
    # 验证本质矩阵约束：x2^T * E * x1 = 0
    constraint_value = np.dot(x2.T, np.dot(E_simulated, x1))
    print(f"使用模拟参数的本质矩阵约束值: {constraint_value:.10f} (应接近0)")
    
    # 使用恢复的参数验证
    point_3d_right_recovered = np.dot(best_R, point_3d) + best_T
    x2_recovered = point_3d_right_recovered / point_3d_right_recovered[2]
    constraint_recovered = np.dot(x2_recovered.T, np.dot(E_simulated, x1))
    print(f"使用恢复参数的本质矩阵约束值: {constraint_recovered:.10f} (应接近0)")
    
    # 总结验证结果
    print("\n" + "=" * 70)
    print("验证结果总结")
    print("=" * 70)
    
    success = (min_R_error < 1e-5 and 
               min_T_direction_error < 1e-5 and 
               abs(constraint_value) < 1e-10 and
               abs(constraint_recovered) < 1e-10)
    
    if success:
        print("✅ 本质矩阵定理验证成功！")
        print("✓ 旋转矩阵恢复准确")
        print("✓ 平移向量方向恢复准确") 
        print("✓ 本质矩阵约束满足")
        print("✓ 定理得到验证")
    else:
        print("❌ 本质矩阵定理验证存在一些问题")
        if min_R_error >= 1e-5:
            print("✗ 旋转矩阵恢复误差较大")
        if min_T_direction_error >= 1e-5:
            print("✗ 平移向量方向恢复误差较大")
        if abs(constraint_value) >= 1e-10:
            print("✗ 本质矩阵约束不满足")
    
    return success

# 执行验证
if __name__ == "__main__":
    # 设置随机种子以确保结果可重现
    np.random.seed(42)
    
    # 执行本质矩阵验证
    result = verify_essential_matrix_theorem()
    
    print("\n" + "=" * 70)
    print("代码执行完成")
    print("=" * 70)