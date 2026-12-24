# JimmyBot D4.1｜OpenArm 病房移動操作機器人

[![OpenArm checks](https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm/actions/workflows/openarm.yml/badge.svg)](https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm/actions/workflows/openarm.yml)
[![Isaac Sim](https://img.shields.io/badge/Isaac%20Sim-PhysX-556E18)](robots/openarm/JimmyBot_D41/OpenArm_Ward.usda)
[![ROS 2](https://img.shields.io/badge/T35-ROS%202%20Humble-203B63)](robots/openarm/JimmyBot_D41/navigation/)

**研究問題**　雙臂姿勢、負載和升降架位置如何影響移動平衡與煞停？本倉庫維護 JimmyBot D4.1 專用的病房模型、測試面板與雙機導航程式。

[安裝與啟動](robots/openarm/README.md) · [實驗與協作](CONTRIBUTING.md) · [建模假設](robots/openarm/JimmyBot_D41/README.md) · [版本紀錄](CHANGELOG.md) · [引用](CITATION.cff)

![JimmyBot D4.1 雙臂放下、前舉與側舉的模型圖，非實機照片](robots/openarm/views/Poses.png)

## 選擇工作模式

| 目標 | 模式 | 檔案 |
| --- | --- | --- |
| 初次開啟，檢查模型、輪組與場景引用 | WARD | [病房場景](robots/openarm/JimmyBot_D41/OpenArm_Ward.usda) |
| 比較 B0–B3 的前進與倒車急煞 | BRAKE | [控制面板](robots/openarm/JimmyBot_D41/OpenArm_panel.py) · [升降架參數](robots/openarm/JimmyBot_D41/lift.json) |
| 以 T35 建圖、定位與導航 | NAV | [配對程式](robots/openarm/JimmyBot_D41/navigation/) · [車體設定](robots/openarm/JimmyBot_D41/navigation/ward_vehicle_profile.json) |

首次下載請用 Git LFS。依[部署指南](robots/openarm/README.md)分別取得 Isaac Sim 和 T35 的 ZIP，選擇模式後再執行[啟動器](robots/openarm/JimmyBot_D41/Open_JimmyBot_D41.py)。NAV 只使用雙臂放下、零下降、空載配置。

## 系統架構

```mermaid
flowchart LR
    A["OpenArm 雙臂與升降架"] --> B["JimmyBot D4.1 六輪底盤"]
    B --> C["Isaac Sim PhysX"]
    C --> D["BRAKE 控制器與資料紀錄"]
    C --> E["NAV 感測器與 UDP"]
    E --> F["T35 建圖、定位、規劃"]
    F --> G["OmniGraph 車輪控制"]
    G --> C
```

車體沿用 V66 底盤，場景路徑仍包含 `AGV_configured_v66`。本版 T35 內附 V66 2.3 核心。請使用同一版本的車體外框、關節、通訊和場景檔。

## 證據與限制

[11 筆離線 CPU 測試](robots/openarm/JimmyBot_D41/CPU_tests.csv)可核對模型與控制計算。整合版 Isaac Sim 操作、雙機導航及實車表現仍待驗收。模型示意、模擬量測、估測與實機量測分開記錄。

[上游來源與修改](robots/openarm/JimmyBot_D41/reference/README.md) · [OpenArm 授權](robots/openarm/JimmyBot_D41/LICENSE.txt) · [檔案校驗](robots/openarm/SHA256SUMS.txt)
