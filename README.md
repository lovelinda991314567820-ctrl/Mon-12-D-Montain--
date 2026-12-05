# 🎲 問答蛇梯王 3D（網頁版）

前端：`static/index.html`（HTML + Three.js 3D：3D 棋盤、棋子跳躍動畫、3D 骰子、蛇梯 3D 模型）
後端：`app.py`（Python 標準函式庫，免安裝套件）＋ `game.py`（遊戲規則）＋ `questions.py`（題庫）

## 執行
    python app.py
然後用瀏覽器開 http://127.0.0.1:8000
（需要 Python 3.8+。換埠：`PORT=9000 python app.py`；讓同網段手機連線：`HOST=0.0.0.0 python app.py`）

第一次執行會自動下載 three.js 存到 `static/three.min.js`（之後可離線）；若下載失敗，網頁會改由 CDN 載入（需連網）。
操作：拖曳旋轉視角、滾輪／＋－縮放、🎥 重設視角。

## 調整
- 規則數值（終點、人數、卡片數量、鎖定棋數）：`game.py` 最上方常數
- 新增題目：`questions.py` 的 `ORIGINAL_QUESTIONS`，格式 `("分類","題目","正解",["錯1","錯2","錯3"],"詳解")`
