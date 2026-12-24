# JimmyBot D4.1｜OpenArm 病房車體

[![Model](https://img.shields.io/badge/JimmyBot-D4.1-176568)](JimmyBot_D41/) [![URDF](https://img.shields.io/badge/OpenArm-V1%20reference-355389)](JimmyBot_D41/reference/) [![CPU](https://img.shields.io/badge/ovphysx-CPU%20only-82531B)](JimmyBot_D41/CPU_tests.csv)

![雙臂放下、前舉與側舉的模型示意，非實機量測](views/Poses.png)

圖為 Design3 模型姿勢示意。下方三個入口分別用於模型檢查、急煞模擬及雙機導航。這台車使用自己的車體設定與導航目錄，請勿套用舊病房的 CustomRobot v3 設定。

## 取得部署檔

在已安裝 Git LFS 的電腦執行下列命令。直接下載 GitHub 自動產生的原始碼 ZIP 可能只有 LFS 指標。

```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --branch main --single-branch https://github.com/Jimmy0108/Isaac_sim_sickroom_pathplanning_openarm.git JimmyBot-D41
cd JimmyBot-D41
git lfs pull
python3 robots/openarm/check.py --full
```

| 放置位置 | 使用的檔案 | 第一次操作 |
| --- | --- | --- |
| Isaac Sim | [JimmyBot_D41.zip](JimmyBot_D41.zip) 與 [啟動程式](JimmyBot_D41/Open_JimmyBot_D41.py) | 將 ZIP 放進可寫入的 `/workspace`，時間軸 Stop，儲存目前工作 |
| T35 | [JimmyBot_D41_T35.zip](JimmyBot_D41_T35.zip) | 只在 NAV 模式需要。解壓後進入 `navigation/` |

在 Isaac Sim Script Editor 開啟啟動程式，先改開頭的 `MODE`，再執行。若 ZIP 放在其他路徑，請同步修改 `folder`。啟動器會沿用同名資料夾，換版本前請先備份並移走舊資料夾。切換控制器前重啟 Isaac Sim。

```mermaid
flowchart TD
    A["Stop 並選擇模式"] --> W["WARD · 病房與車體稽核"]
    A --> B["BRAKE · 平地急煞"]
    A --> N["NAV · 病房導航"]
    B --> S["單次或空載 AUTO 8"]
    N --> T["專用 T35 程式與配對金鑰"]
    S --> D["D4_data 實驗輸出"]
```

### WARD｜初次檢查

先選 `WARD`。確認 [病房場景](JimmyBot_D41/OpenArm_Ward.usda) 可開啟、雙臂與升降架完整，檢視車體稽核紀錄。若出現缺失引用，先確認 ZIP 已完整下載。未完成車體檢查前不要啟動導航。

### BRAKE｜平地試驗

`BRAKE` 是程式預設。先用 Down、下降 0、兩手 0 kg 執行一次 RUN。AUTO 8 固定當前姿勢與滑台，強制空載，執行前進與倒車各 B0–B3。手臂姿勢是初始條件，沒有模擬抬臂過程。輸出在 `D4_data/`。負載以虛擬質量近似，輸入上限不代表額定承重。

### NAV｜Isaac Sim 與 T35

1. 僅用 Down、下降 0、空載。先核對 ROS Bridge、車頭與左右輪方向。D4.1 沿用 profile 內的識別字 `JimmyBot_D4_Down`。
2. 在 T35 的 `navigation/` 目錄執行 `python3 ward_relay.py --generate-key`，已有配對則沿用。將同一份 `ward_relay.key` 安全放入 Isaac Sim 的 `JimmyBot_D41/navigation/`。
3. 選 `NAV` 建立控制圖，確認成功後 Play。在 T35 設定 `WARD_A6000_HOST` 為 Isaac Sim 主機位址，再執行 `python3 t35_start.py`。
4. 先確認停車、雷達盲區與轉彎淨空。外伸姿勢缺少相應的外框及高處避障驗收，不用於導航。

## 資料來源與驗證界線

- [CPU 測試](JimmyBot_D41/CPU_tests.csv) 共 11 筆，包含 Down 的八種組合及三次額外測試。僅供離線執行核對，尚未證實 Kit、雙機導航、實體接觸或實車表現。
- [滑台設定](JimmyBot_D41/lift.json) 包含待校準的質量、行程、剛性與阻尼。[尺寸圖](views/Dimensions.png) 屬模型資料。詳見[建模假設與限制](JimmyBot_D41/README.md)。
- [OpenArm 原始版本與修改說明](JimmyBot_D41/reference/README.md) · [原始授權](JimmyBot_D41/LICENSE.txt) · [修改版 URDF](JimmyBot_D41/Design3_arms_candidate.urdf)。上游授權只適用其涵蓋的內容，未替其他病房或廠商資產另行授權。
- [檔案雜湊](SHA256SUMS.txt)。此版本僅收錄 OpenArm 模型與對應測試。
