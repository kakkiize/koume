# 梅乃園幼稚園 保護者ガイド（Webアプリ＋FAQ）

保護者からの細かな問い合わせを減らすための「自己解決FAQ Webアプリ」一式です。

## フォルダ構成
- `build/data.py` … FAQの元データ（**ここを編集します**）。CATS＝カテゴリ定義、FAQ＝各Q&A。
- `build/gen.py` … data.py から各成果物を再生成するスクリプト。
- `web/umenono-guide.html` … プレビュー用。ダブルクリックでブラウザで開けば単体で動きます（検索・カテゴリ・開閉）。
- `gas/Code.gs` / `gas/Index.html` … Google Apps Script で公開する場合のコード。
- `data/FAQ.csv` / `data/umenono-faq-template.xlsx` … スプレッドシート用データ。
- `docs/公開手順.md` … Apps Scriptでの公開手順。
- `docs/FAQ変換テンプレート.md` … 既存書類をQ&A化するときの型。

## 編集〜反映の流れ
1. `build/data.py` の FAQ を編集（文言の追加・修正）。
   - 各行は `(cat, q, who, when, what, a, c)`。
   - `cat` は gyoji / touen / jimu / kenko / sukoyaka のいずれか。
   - `who/when/what` を空にすると「要点バー」は非表示。
   - `c`（💛クッション）は共感ファースト・園はサポーターのトーンで。
2. 再生成：プロジェクト直下で `python build/gen.py`
   - 必要: `pip install openpyxl`
3. 確認：`web/umenono-guide.html` をブラウザで開く。
4. 公開：
   - スプレッドシート方式 … `data/FAQ.csv` を Google スプレッドシートに「ファイル > インポート > 現在のシートを置換」。Apps Scriptに `gas/Code.gs` と `gas/Index.html` を貼り、ウェブアプリとしてデプロイ（詳細は docs/公開手順.md）。
   - データはスプレッドシート側にあるため、文言の修正はシート編集だけで反映され、コードの貼り替えは不要です。

## トーン方針（FAQ作成の基準）
- A（回答）＝簡潔に事実。❤️（クッション）＝温かく、教育的な意義と励まし（上からでも下からでもない同じ目線）。
- 規律は「お子様の安心・成長のため」と目的を添える。命令形は避ける。
- 例外・個別事情は「パステルでご相談ください」の導線を必ず添える。

## メモ
- 金額・日付はR8年度（2026年度）時点。年度更新時に data.py を見直す。
- 登園9:00は行政区分、実際の活動開始は10:00。
