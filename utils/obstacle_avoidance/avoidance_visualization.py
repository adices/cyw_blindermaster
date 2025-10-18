from matplotlib import pyplot as plt


def visualization(adjusted_point_set, finded_path, security_r):
    # 创建一个新的图形窗口
    fig = plt.figure(figsize=(8, 8))

    # 创建一个散点图
    plt.scatter([x for x, z in adjusted_point_set], [z for x, z in adjusted_point_set], s=2, c='g', label='Obstacles')

    if finded_path:
        plt.scatter([x for x, z in finded_path], [z for x, z in finded_path], s=2, c='r', label='Path')

    if security_r:
        plt.scatter([x for x, z in security_r], [z for x, z in security_r], s=2, c='b', label='security_R')
    # 设置坐标轴范围
    plt.xlim((0, 10))
    plt.ylim((-1, 10))

    # 设置坐标轴标签
    plt.xlabel('X')
    plt.ylabel('Z')

    plt.legend()
    plt.show()
