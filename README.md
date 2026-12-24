# JimmyBot D4.1｜OpenArm 病房移動操作機器人

[![OpenArm checks](https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm/actions/workflows/openarm.yml/badge.svg)](https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm/actions/workflows/openarm.yml)
[![Isaac Sim](https://img.shields.io/badge/Isaac%20Sim-PhysX-556E18)](robots/openarm/JimmyBot_D41/OpenArm_Ward.usda)
[![ROS 2](https://img.shields.io/badge/T35-ROS%202%20Humble-203B63)](robots/openarm/JimmyBot_D41/navigation/)

**研究問題**　雙臂姿勢、負載和升降架位置如何影響移動平衡與煞停？本倉庫維護 JimmyBot D4.1 專用的病房模型、測試面板與雙機導航程式。

[安裝與啟動](robots/openarm/README.md) · [實驗與協作](CONTRIBUTING.md) · [建模假設](robots/openarm/JimmyBot_D41/README.md) · [雙人協作](#雙人協作) · [版本紀錄](CHANGELOG.md) · [引用](CITATION.cff)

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

## 雙人協作

**一個任務開一個短期分支，可自行合併或請同學審查。** `main` 保存整合版本。先在 Issue 寫下負責人、基準版本、預期行為和驗收條件。跨車型功能在兩個倉庫各開 PR，互貼連結，分別驗證。

| 工作 | 分支範例 | 審查重點 |
| --- | --- | --- |
| 開發者 A 新增演算法 | `feat/lift-aware-braking` | 加入升降高度與負載輸入，保留原控制器及回退方式 |
| 開發者 B 建立測試 | `test/payload-sweep` | 固定姿態、左右負重及升降高度，檢查輪胎接觸 |

先約定訊號名稱、單位及正負方向。兩人各開自己的任務分支，避免同時編輯同一個 USD。只改實驗輸入重跑時，用新的 session 記錄即可。

### 1. 從最新主線開始

首次使用先安裝 Git LFS 並複製本倉庫。已有本機副本可直接從第二段開始。

```bash
git lfs install
git clone https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm.git
cd Isaac_sim_sickroom_pathplanning_openarm
```

```bash
git status
git switch main
git pull --ff-only origin main
git switch -c feat/lift-aware-braking
```

### 2. 修改、測試、推送

以下以修改既有檔案為例。用 `git add -p` 逐段選擇，新增檔案另用 `git add 檔案路徑`。排除金鑰、私人位址和未整理的日誌。

```bash
python3 robots/openarm/check.py
git add -p
git diff --cached
git commit -m "feat: adapt braking to lift height"
git push -u origin HEAD
```

**驗收證據**　離線檢查只核對原始碼、設定、URDF 及既有 CPU 紀錄。改動模型後在 Isaac Sim 核對關節限制、六輪接觸及停穩，發布包變更依[完整檢查](CONTRIBUTING.md)驗證。 記下測試提交 SHA、物理頻率、初速、煞停距離、Jerk 計算方式與失敗案例。分開標示模擬量測、實機量測、離線計算與估測，未測項目請明列。

### 3. 審查與合併

1. **作者**在 GitHub 選 **Pull requests → New pull request**，base 選 `main`，compare 選自己的分支。依範本附上基準比較、重跑步驟和回復方式。尚未完成可先開 Draft。
2. **互審為選用**。你們可以自由推送工作分支。若改動煞車、關節或碰撞設定，建議請同學在 **Files changed** 檢查差異並重跑關鍵案例，從 **Review changes** 選 **Request changes** 或 **Approve**。作者修正後推回同一分支。
3. **合併者**確認 `openarm` 通過、討論已解決，即可自行合併。主線禁止直接推送，不要求他人核准。若有正式的變更要求，先處理再合併。若主線已更新，先用 **Update branch** 或在工作分支執行 `git fetch origin`、`git merge origin/main`，解完衝突後測試並推送。最後選 **Squash and merge**，確認標題能說明這次變更。
4. **合併後**用 **Delete branch** 清理該次短期分支，保留研究資料分支。兩人都回到本機主線同步。正式實驗另記實際驗證的提交，合併後重測再標記版本。

```bash
git switch main
git pull --ff-only origin main
git fetch --prune origin
```
