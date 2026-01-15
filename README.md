# AOTU_cons: 高通量层错与孪晶结构生成工具

本项目用于自动化生成各种金属（以 FCC 铜为例）的层错、孪晶、多晶及复杂切胞结构，支持 VASP 格式输出。旨在为机器学习势函数训练（如 DP 势）或高通量 DFT 计算提供丰富、规范的结构样本。

## 📁 目录结构

```text
AOTU_cons/
├── Project_Config.py           # 【全局配置文件】所有参数在此修改
├── Run_Project_Main.py         # 【主入口脚本】一键运行所有任务
├── Lib_Structure_Builder.py    # [库] 基础晶体结构构建与原子操作库
├── Task_GSFE_Generator.py      # [任务] 广义层错能 (GSFE) 曲线结构生成
├── Task_Grid_Cutter.py         # [任务] 均匀网格切胞 (Grid Cutting)
├── Task_Basic_Cell_Builder.py  # [任务] 基础晶胞与单空位生成
├── Task_Stacking_Enumerator.py # [任务] 层错堆垛序列穷举
├── twin_complex/               # [数据源] 存放待切割的复杂大结构文件 (.vasp)
└── outputs/                    # [输出] 所有生成的结构文件存放于此
```

## 🚀 快速开始

1.  **配置参数**：
    打开 `Project_Config.py`，根据需求修改参数。
    *   **材料参数** (`MAT_CONFIG`): 元素类型、晶格常数、尺寸等。
    *   **任务开关**: `GSFE_TASKS` (层错), `CUTTING_CONFIG` (切胞), `BASIC_GEN_CONFIG` (基础), `STACKING_ENUM_CONFIG` (穷举)。

2.  **准备数据 (可选)**：
    如果你需要执行“均匀切胞”任务，请将大尺寸的结构文件（如 OVITO 导出的多晶/孪晶模型）放入 `twin_complex` 文件夹中。脚本会自动修复缺失的元素符号（如 `Type_1`）。

3.  **运行程序**：
    在终端中运行主程序：
    ```bash
    python Run_Project_Main.py
    ```

4.  **查看结果**：
    生成的文件将保存在 `outputs/AOTU_run/<日期_时间>/` 目录下，分类存放。

## ✨ 功能详解

### 1. 广义层错能 (GSFE) 批量生成
*   **模块**: `Task_GSFE_Generator.py`
*   **功能**: 生成计算 Gamma Surface 所需的各种滑移结构。
    *   **1D Main Path**: 沿 [11-2] 方向的主滑移路径。
    *   **1D Secondary Path**: 沿 [1-10] 方向的次级滑移路径。
    *   **2D Surface**: 完整的 Gamma Surface 二维网格采样。
    *   **Key Points**: 高对称点（如层错位置、孪晶位置）的精确结构。
    *   **Relax 设置**: 自动生成 `Selective Dynamics` 标记，固定底层原子，允许顶层弛豫（FFT 模式）。

### 2. 均匀网格切胞 (Grid Cutting)
*   **模块**: `Task_Grid_Cutter.py`
*   **功能**: 将大型复杂结构（如孪晶、多晶）像“切魔方”一样均匀切割成小块。
*   **特性**:
    *   自动读取 `twin_complex` 目录下的所有 `.vasp` 文件。
    *   **自动修复**: 能够识别并修复 OVITO 导出的 `Type_1` 等未知元素符号。
    *   **自适应**: 根据设定的网格尺寸（如 10x10x10 Å）自动计算切割份数。
    *   **筛选**: 仅保存原子数在指定范围内（如 10~10000）的子块。

### 3. 层错堆垛穷举 (Stacking Enumeration)
*   **模块**: `Task_Stacking_Enumerator.py`
*   **功能**: 穷举指定层数下所有可能的 FCC(111) 堆垛序列。
*   **规则**:
    *   相邻层堆垛不同 (A≠B, B≠C...)。
    *   首尾层堆垛不同 (满足周期性边界条件)。
*   **输出**: 生成所有合法序列对应的原子结构文件（如 `8L_0001_ABCABCAB.vasp`）。

### 4. 基础晶胞构建 (Basic Cell)
*   **模块**: `Task_Basic_Cell_Builder.py`
*   **功能**: 生成标准的基础晶胞超胞。
*   **特性**: 支持生成纯相结构或含单空位的点缺陷结构。

## 🛠️ 依赖环境
*   Python 3.8+
*   ASE (Atomic Simulation Environment)
*   NumPy

安装依赖：
```bash
pip install ase numpy
```

## 📝 更新日志
*   **2026-01-12**: 
    *   重构项目结构，分离配置与逻辑。
    *   新增 `Task_Grid_Cutter`，支持对任意大结构进行均匀网格切割与元素修复。
    *   集成层错堆垛穷举功能。
    *   优化 GSFE 生成逻辑，支持全自动 Z 轴周期性修复。
