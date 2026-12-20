# -*- coding: utf-8 -*-
"""画检索分数的柱状图：按数据库行号 01~10 排列，最高分高亮。"""
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def make_score_chart(scores, labels, out_path):
    """scores：每条记录的相似度；labels：行号 01~10；out_path：保存路径。"""
    scores = np.asarray(scores)                         #转成数组，方便找最大值
    best = int(np.argmax(scores))                       #最高分所在的行号
    colors = ["#f0b429" if i == best else "#8ab4f8"     #最高分用橙色，其余蓝色
              for i in range(len(scores))]

    fig, ax = plt.subplots(figsize=(8, 3))
    ax.bar(range(1, len(scores) + 1), scores, color=colors)

    ax.set_xticks(range(1, len(scores) + 1))            #横轴刻度1~10
    ax.set_xticklabels(labels)                          #显示01~10
    ax.set_xlabel("Gallery row")                        #横轴：数据库行号
    ax.set_ylabel("Similarity score")                   #纵轴：相似度
    ax.set_title("Match scores by gallery row")         #标题
    ax.grid(axis="y", alpha=0.3)                        #横向网格

    out_path = Path(out_path)                           #允许传字符串或Path
    out_path.parent.mkdir(parents=True, exist_ok=True)  #目录不存在就建
    fig.tight_layout()                                  #自动调整边距
    fig.savefig(out_path, dpi=140)                      #保存图片
    plt.close(fig)                                      #关画布，释放内存
    return out_path                                     #返回保存路径
