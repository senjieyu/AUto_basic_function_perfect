# -*- coding: utf-8 -*-
# Task_Stacking_Enumerator.py
#
# 【层错堆垛穷举生成任务】
# 功能说明：
# 1. 穷举指定层数的所有可能的 FCC(111) 堆垛序列。
#    - 规则1: 相邻层不同 (A!=B, B!=C...)
#    - 规则2: 首尾层不同 (满足周期性边界条件)
# 2. 根据堆垛序列构建原子结构。
# 3. 输出 VASP 文件。

import os
import numpy as np
from ase import Atoms
from ase.io import write as ase_write

def build_cu111_from_stacking(stacking: str, nx: int, ny: int, a: float, element: str):
    """
    根据堆垛序列构建 FCC(111) 结构
    """
    stacking = stacking.strip().upper()
    if len(stacking) == 0 or any(ch not in "ABC" for ch in stacking):
        raise ValueError("Stacking must be non-empty and contain only A/B/C")

    nlayer = len(stacking)

    # FCC 几何参数
    # HEX 晶格常数 a_hex = a / sqrt(2)
    # 层间距 d111 = a / sqrt(3)
    a_hex = a / np.sqrt(2.0)
    d111 = a / np.sqrt(3.0)

    # 晶格矢量
    # a1: [a_hex, 0, 0]
    # a2: [0.5*a_hex, 0.5*sqrt(3)*a_hex, 0]
    # a3: [0, 0, nlayer * d111] (垂直)
    a1 = np.array([a_hex, 0.0, 0.0])
    a2 = np.array([0.5 * a_hex, 0.5 * np.sqrt(3.0) * a_hex, 0.0])
    a3 = np.array([0.0, 0.0, nlayer * d111])

    # 层间位移矢量 (A -> B -> C)
    # shift = (a1 + a2) / 3.0  (对应 1/3 <11-2> 方向滑移)
    shift = (a1 + a2) / 3.0
    
    shifts = {
        "A": 0.0 * shift,
        "B": 1.0 * shift,
        "C": 2.0 * shift,
    }

    positions = []
    symbols = []

    for k, letter in enumerate(stacking):
        lateral = shifts[letter]
        z = k * d111
        for i in range(nx):
            for j in range(ny):
                # 笛卡尔坐标 = i*a1 + j*a2 + lateral_shift + z_height
                pos = i * a1 + j * a2 + lateral + np.array([0.0, 0.0, z])
                positions.append(pos)
                symbols.append(element)

    atoms = Atoms(
        symbols=symbols,
        positions=np.array(positions),
        cell=np.vstack([nx * a1, ny * a2, a3]),
        pbc=(True, True, True),
    )
    atoms.wrap(eps=1e-12)
    return atoms


def enumerate_stackings(nlayer: int):
    """
    穷举层数 = nlayer 的所有合法堆垛
    规则:
      1) 相邻层不同
      2) 首层 != 尾层 (周期性)
    """
    if nlayer < 2:
        raise ValueError("nlayer must be >= 2")

    letters = ("A", "B", "C")
    results = []

    def dfs(prefix):
        k = len(prefix)
        if k == nlayer:
            if prefix[0] != prefix[-1]:
                results.append("".join(prefix))
            return

        for ch in letters:
            # 规则1: 相邻不同
            if k > 0 and ch == prefix[-1]:
                continue
            prefix.append(ch)
            dfs(prefix)
            prefix.pop()

    dfs([])
    return results


def run_from_config(config, out_root_dir):
    """
    执行入口
    """
    if not config.get("enable", False):
        print("[StackingEnum] Task disabled.")
        return

    # 读取配置
    nlayer = config.get("n_layers", 6)
    nx = config.get("nx", 4)
    ny = config.get("ny", 4)
    element = config.get("element", "Cu")
    lattice_a = config.get("lattice_a", 3.615)
    
    output_subdir = config.get("output_subdir", "40_stacking_enum")
    out_dir = os.path.join(out_root_dir, output_subdir)
    os.makedirs(out_dir, exist_ok=True)
    
    print(f"\n>>> [StackingEnum] Starting enumeration for {nlayer} layers...")
    
    # 穷举
    stackings = enumerate_stackings(nlayer)
    print(f"    Total valid stackings: {len(stackings)}")
    
    count = 0
    for idx, seq in enumerate(stackings, start=1):
        try:
            atoms = build_cu111_from_stacking(seq, nx, ny, lattice_a, element)
            
            # 文件名
            fname = f"{element}_111_{nlayer}L_{idx:04d}_{seq}.vasp"
            fpath = os.path.join(out_dir, fname)
            
            ase_write(fpath, atoms, format="vasp", vasp5=True, sort=True, direct=True)
            count += 1
        except Exception as e:
            print(f"    [Error] Failed to build {seq}: {e}")
            
    print(f">>> [StackingEnum] Done. Generated {count} structures in {out_dir}")
