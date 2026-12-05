---
name: rank-store-screens
description: bloxd.io の HyperRank ストア画面をお手本に、二次創作の「◯◯Rank」(UltraRank・MegaRank など)のストア画面を2枚(3840×2160 の PNG)作る。新しいスキンの部品(ペット・頭・背中・服・オーラ・マント・ランクのネームタグ)も作って、複製スキンビューアに足し、全身像と報酬サムネを撮って画面に載せる。「新しいランクを作って」「◯◯Rankの画面を作って」「UltraRank/MegaRank みたいなのをもう1つ」と言われた時、また、オリジナルの新キャラのスキンパック(コスメパック)を作る時(ストアのバンドル欄・パック詳細画面・12人の一覧画像・紹介文。「新しいスキンパックを作って」「キャラパックを作って」)、または「/rank-store-screens」で使う。公開はしない(頼まれたときだけ)。
---

# rank-store-screens(二次創作ランクのストア画面の作り方)

本家 HyperRank ストア(1920×1080)の**実寸の部品**を組み直して、ランク違いの画面を2枚作る道具一式。お手本は `examples/` の **Hyper(本家の再現)/ Ultra(紫・ドラゴン)/ Mega(赤・イースター)**。

- 1枚目: 正面向きのスキン + Bigger limits(本家そのまま、数字だけ変える)+ Block Pass + Combat & extras(下は購入バーで途中で切れる)
- 2枚目: 後ろ向きのスキン + **下へスクロールした見た目**(上に Combat & extras の下半分が見切れ、その下に Survival power、さらに下に Colourful names など4つのタイル)。スクロールバーのつまみは一番下
- 数字・価格・特典は**すべて想像**。確認していないことを、確認済みのように書かない。公開サイトには出さない(頼まれたときだけ)。

## フォルダの中身
```
rank-store-screens/
  SKILL.md
  tools/    スクリプト一式
    new_rank.py          新しいランクの作業フォルダを作る(最初にこれ)
    partslib.py          箱を組む道具(Pal / Mesh.box / rot)
    gen_mega_parts.py    部品を作ってビューアに足す(雛形。Mega 版)   → gen_parts.py にコピーされる
    gen_parts_ultra.py   同じ Ultra 版(ドラゴン・王冠・羽の作り方の参考)
    gen_mega.py          画面2枚を作る(雛形。Mega 版)                → gen_page.py にコピーされる
    gen_ultra.py         同じ Ultra 版(紫)
    snap.py              本家の部品(snap2.json)を HTML にする道具(Part / load / render)
    export_png.py        ヘッドレス Edge で 3840×2160 の PNG にする
    capture_viewer.js    ビューアで全身像とサムネを撮る(ブラウザの javascript_tool に貼る)
    crop_assets.py       撮った画像を skin_*.png / thumb_*.png に仕上げる
    recv.py / srv.py     画像の受け口(8794)/ 大きな HTML を配るサーバー
    extract_real_page.js 本家の見た目が変わったときに snap2.json を作り直す
    extract_pass.js / passlib.py / gen_pass.py / gen_pass_parts.py / gen_fx.py / export_pass.py  Block Pass 画面(下の節)
  assets/
    hyperrank_16x9.html  画面の枠(上のバー・タイトル)の元
    snap2.json           本家ストアの部品(位置・大きさ・色・フォント)
    skinviewer_base.html 複製ビューアの元(公式モデル+公式アトラス+ネームタグ+紫マント。ペット等なし)
    logo_src.svg         ロゴの元データ(稲妻 + きらめき。青)。色を替えて各ランクのロゴにする
  examples/
    hyper/  本家 HyperRank の再現(hyperrank_16x9.png/html)と Block Pass の再現(pass_16x9.*)
    ultra/  UltraRank の完成品(PNG 2枚・HTML・skinviewer_ultra.html・スキン画像・サムネ・ロゴ)
    mega/   MegaRank の完成品(同上)
```

## 手順
前提: Python(Pillow)、Edge(`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`)、Claude のビルトインブラウザ、ネット接続(画面の Font Awesome 6.5.2 を cdnjs から読む)。

1. **作業フォルダを作る**: `python <skill>\tools\new_rank.py <作業場所> <名前>`(例: `giga`)。`<作業場所>\hyperrank-preview\`(画面の枠)と `<作業場所>\giga-preview\`(ここで作業)ができる。雛形は Mega。
2. **部品を作る** `gen_parts.py`(Mega 版を書き換える)。中身は 4 つ:
   - ペット(`pet_<名前>`): `Pal`(色の表)+ `Mesh.box` で体・頭・耳などを組み、`nodes`(PetRoot→Root→…)と `anim`(位置・回転のキーフレーム)を作る。`PS` で大きさ。顔は**小さく単純に**(大きな口まわり・ほっぺ・口を足すと不気味になる。目は縦長の黒 + 白いハイライト、鼻は小さく)。
   - 頭(`hat_*`)・背中(`back_*`): `attach(mesh, pal, dest, node, texname)` で ATTACH 形式に。頭は `Head/HeadMesh`、背中は `TorsoNode/BodyMesh_back`。背中のものは**上のほう(肩甲骨の高さ)**から出す。**頭にめり込ませない**(後ろへ流す)。**羽などの重なる部品は、1枚ごとに奥行きをずらす**(同じ面が重なるとちらつく=z-fighting)。左右対称にするときは `flip=True`(面の向きが裏返るのを防ぐ)。
   - 服(`body_*`/`legs_*`/`shoes_*`): 公式の既存セル(`body_4_4` など)の色を、画素の多い順に THEME へ置き換えて、アトラスの**空きセル**に貼る(`free_cells`)。防具ではなく普通の服にする(防具にすると怒られる)。報酬サムネ用に灰色一色の `skin_grey` も足す。
   - マント(`cape_*`): 既存の `cape_ultra` 画像の色相を回して作る。
   - オーラ(`aura_*`): 小さなスプライト(星・卵など)が足元から昇る。**出しすぎない**(RATE は 8〜9、LIFE 3)。
   - ネームタグのランク: `RANKS` に `{label, icon:'zap', main, shadow}` を足す。
   実行: `python gen_parts.py` → `skinviewer_<名前>.html`。
3. **撮る**: `python srv.py . 8798` と `python recv.py renders 8794` を起動(バックグラウンド)。ブラウザで `http://127.0.0.1:8798/skinviewer_<名前>.html` を開き、**ペインを表に出す**(`mcp__ccd_view__show_pane` で preview。隠れていると描画が止まり、古い絵が撮れる)。読み込み後に `tools/capture_viewer.js` を(id と名前を書き換えて)`javascript_tool` で実行。ページは起動時に一度自分で再読み込みするので、**スクリプトが途中で切れたら、落ち着いてからもう一度**。撮れたら `python crop_assets.py renders` → `skin_front.png` `skin_back.png` `thumb_*.png`。**目で見て確認**(めり込み・ちらつき・顔)。
4. **画面を作る** `gen_page.py`(Mega 版を書き換える): 色(`CMAP` と head の置換)、ロゴ(`logo_src.svg` の色を替える)、文言、数字、行(`A/A2/B1/B2`)、価格、サムネの名前。`python gen_page.py` → `<名前>rank_fanmade.html` / `_p2w_fanmade.html`。
5. **PNG にする**: `python export_png.py`(3840×2160)。**必ず目で見て確認**してから渡す。1枚目の数字の幅・行の重なり・ロゴ・Social の緑バッジ(32)・gem 99,999(カンマ付き)を見る。
6. 渡すときは `SendUserFile`。公開サイトや GitHub への反映は、頼まれたときだけ。

## Block Pass 画面(UltraPass)  ※「いまの公式」の寸法で作る(並びは公式と変えてよい。ジェム袋などは19番目以外でもよい)
本家の Block Pass は**いまの公式を実測**して作る(古い手作りの再現は寸法が全然違った)。公式は、有料(Hyper)の段と無料の段の2段で、20マス。マスは画像(ペット・服・効果・エモート)・「4× XP」の文字・ゲームの絵つきコイン(Pirates/Greenville Gold、SMP の宝くじ券)・「+370 bonus on 2,100 SuperGems」のジェム袋。右端に金の枠の「FINAL REWARD」。横にスクロールするので、**左端と右端の2枚**を作る(左: tier 1〜、右: 〜20)。
手順:
1. `tools/extract_pass.js` で公式を取る(要ログイン。`recv.py <作業>/renders 8801` を起動)→ `renders/pass_s0.json` `pass_s1.json`(すでに `assets/pass/` にある。公式が変わったら取り直す)。
1b. 左の札は `tools/extract_ticket.js`(rotate・clip-path・疑似要素つき)。
2. 画像を作る: `gen_pass_parts.py`(ビューアに**エモート**(公式 EMOTES と同じ形式。骨ごとの回転)と無料の服 Hatchling を足す)→ ビューアでサムネとエモートの姿勢を撮る(エモートは `__emote.set(id)` のあと `state.start` を固定して一コマ撮る)→ `gen_fx.py`(プロフィール効果の画像 fx_*.png と、サムネの仕上げ)。
3. `gen_pass.py`(`passlib.py` を使う)で HTML 2枚 → `export_pass.py` で 3840×2160 の PNG。マスの種類と並びは公式のまま、中身(名前・画像・数字)だけ UP / FREE の表で差し替える。色は青 → 紫(色相 +40°)。
- 無料の段: 公式と同じ数字のコイン・宝くじ・ジェム・XP はそのまま。服・効果・エモートだけ非クリスマスに(Hatchling の緑の服)。
- ネームタグは Block Pass の報酬にしない(ランク購入で解放)。効果は公式と同じ「◯◯ Profile Effect」。エモートは Emote。
- 左の札(チケット)は**公式の形のまま**(傾き rotate・切り欠き clip-path・光の筋・ラベルの光線)。平らな部品では作れないので `extract_ticket.js` で取った HTML(`assets/pass/ticket_*.json`)を差し込む。未購入の「灰色っぽさ」も公式のまま。平らに分解するだけだと、rotate / clip-path / ::before / ::after が落ちる(公式を見直して比べる)。
- gem の数字は**カンマ付き**(99,999 / 2,100 / 5,500 のように)。
- 名前の文字の幅は、本家の実測と PIL の比(RATIO)で補正している。文字が切れたら RATIO か `set_name` の最大幅を見る。
お手本: `examples/ultrapass/`。

## GomiRank(旧 LoseRank・P2Lose: 払うほど損するネタのランク)
- 値段だけ超高い($99,999/mo・9,999,999 gem)、見た目と効果はゴミ、というネタ版。部品: うんこのペット+ハエ(`pet_lose`)、曲がった段ボールの王冠+よだれ・鼻水(`hat_lose_crown`)、ゴミ袋(`back_lose_bag`)、穴あきボロ服(`body/legs/shoes_lose`。既存セルを色替えして画素を透明に抜く)、くさい煙+ハエのオーラ(`aura_lose`)、泥色マント、ランク LOSE。効果の数字は無料より悪い(Max hearts 3、Respawn 999s、Market tax 99% など)。
- 作り方は普通のランクと同じ(`new_rank.py` → 部品 → 撮影 → 画面)。`tools/gen_parts_lose.py` / `tools/gen_lose.py` が Mega 雛形から作ったもの。例: `examples/lose/`。

- GomiPass(Gomi の Block Pass): `tools/gen_pass_gomi.py`(HUE=215°で黄緑、報酬は全部損: 0× XP、マイナスのコイン・ジェム・宝くじ)+ `tools/gen_fx_gomi.py`(効果8枚+オーラ画像+エモートのサムネ)。エモート3つ(poopSquat / smellFan / faintFlop)は `gen_parts_lose.py` がビューアに足す。例: `examples/gomipass/`。

## MegaPass(Mega の Block Pass 画面)
- `tools/gen_pass_mega.py` が `gen_pass.py` の変数(HUE=135°で青→赤、RANK/TITLE/EMOJI/RAYC/XPMAX、UP/FREE の中身、LOGO、IMG)を差し替えて作る。UltraPass と同じ手順(extract_pass.js の実測 json → gen → export_pass.py)。
- 先に `tools/gen_fx_mega.py`(効果9枚+エモートのサムネ)。エモート3つ(bunnyHop / eggToss / eggWobble)は `gen_rank_viewer.py` が全部入りビューアに足す。撮り方は UltraPass と同じ(`__emote.set`、start を固定、`skin_grey` で灰色の人形にして cv.toDataURL を recv.py へ)。
- 例: `examples/megapass/`、素材: `assets/megapass/`。作業フォルダに pass_s0/s1.json と ticket_*.json(assets/pass/)が要る。

## 全部入りスキンビューア(Ultra+Mega+Hatchling+エモート)  ※更新ウォッチとは別物・公開しない
- 作り方: `tools/gen_rank_viewer.py`(と `partslib.py`)を作業フォルダに置いて実行。元は Ultra 部品+Hatchling+エモートが入った `skinviewer_ultrapass.html`(`ultrapass-preview/`)で、その上に Mega の部品(ペット・うさ耳・卵・服・マント・オーラ・MEGA ネームタグ・グレーのスキン)を重ねる。出力 `skinviewer_ranks.html`。
- 更新ウォッチの「戻る」リンクと版の表示は消してある(公式の更新ウォッチ用 `skin-viewer/` には触らない)。
- 確認: 一覧に pet_ultra/pet_mega、aura_ultra/aura_mega、cape・hat・back、MEGA/ULTRA ランク、エモート(Dragon Roar / Fire Breath / Claw Swipe)があること。
- 例: `examples/rank-skinviewer/skinviewer_ranks.html`

## 決め事(これまでの依頼で固まったもの)
- プレイヤー名は **Arthur**(Dev のレンチ + そのランクの印)。肌・目・眉・髪は本家のプレイヤー 236 Arthur に合わせた id(`skin_0_12 / head_2_2 / eyebrows_3_2 / eyes_0_0`)。
- 左の札(チケット)は**公式の形のまま**(傾き rotate・切り欠き clip-path・光の筋・ラベルの光線)。平らな部品では作れないので `extract_ticket.js` で取った HTML(`assets/pass/ticket_*.json`)を差し込む。未購入の「灰色っぽさ」も公式のまま。平らに分解するだけだと、rotate / clip-path / ::before / ::after が落ちる(公式を見直して比べる)。
- gem の数字は**カンマ付き**(`99,999` / `6,700` / `8,800`。1000 以上は必ず)。右上の gem は **99,999**、Social の緑バッジは **32**(赤は 100 のまま)。右下の「二次創作」の注記は、**今は付けない**(以前は付けていたが、頼まれて消した)。Save 32% のタグも付けない。
- 購入バー: `Subscribe · $XX.99/month` と `Buy 30 days · [gem] N`。タグが無いので、ボタンは本家と同じ形のまま。
- Block Pass: 「Block Pass · Season N: ◯◯ track」、`20 tiers · ends …`、`6 ◯◯ cosmetics`、報酬サムネ4つ(ペット・頭・背中・服。マントとロゴは報酬にしない。マントはヒーローが背中に着る)+「+2」。サムネは**灰色一色のマネキン**(顔・髪なし)。ペットだけは単体。
- 2枚目の向き: 1枚目が正面、2枚目が後ろ向き。**1枚に正面と後ろを並べない**。
- **上位ランクは、全効果が下位ランクより上**(数字も価格も)。同じ数字(例: 復活 0s)になる項目は、下位のほうを下げて差を付ける。「もう少し盛って」と言われたら、全部さらに盛る。
- ロゴは「雷 + きらめき」の単体(卵などで囲まない)。色だけ替える。
- 「Priority queue」のような、本家に無さそうな特典は、**想像だと分かるように伝える**(聞かれたら正直に)。

## 数字の例(すべて想像)
| 項目 | 無料 | Ultra | Mega |
|---|---|---|---|
| Homes / Protectors / Protector time | 3 / 8 / 30 | 12 / 32 / 180 | 24 / 64 / 365 |
| Market listings / Buy orders | 50 / 30 | 250 / 120 | 400 / 200 |
| Map vote / Plots / Friends | ×1 / 5 / 100 | ×3 / 20 / 400 | ×5 / 40 / 800 |
| Max hearts / Respawn / Keep on death | 100 / 5s / 0 | 140 / 2s / 5 | 200 / 0s / 12 |
| Inventory / Moonchest(スロット) | 46 / 36 | 60 / 72 | 90 / 120 |
| Aura gain / Mining / Walk | ×1 / ×1 / +0% | ×2 / ×1.3 / +10% | ×5 / ×2 / +25% |
| Hit damage / Armour wear | ×1 / ×1 | ×1.1 / ×0.6 | ×1.35 / ×0.4 |
| Pets out / Saved looks | 1 / 3 | 3 / 15 | 8 / 40 |
| Market tax / Listing time | 10% / 24h | 5% / 72h | 1% / 168h |
| Daily gold / SuperGems / Extra vote | 0 / 0 / ×1 | 500 / 25 / ×3 | 1,500 / 75 / ×6 |
| 価格 | — | $59.99・6,700 gem | $79.99・8,800 gem |
(Ender chest は本家に無い名前。**Moonchest・36 スロット**が元。Inventory は 46 スロットが元。Fly / Home teleport の行は入れない。)

## はまりどころ
- 本家部品(`snap2.json`)の位置は「変形後」の座標。`transform` は外してから描く(`recolor` がやっている)。
- スタイル文字列に `font-family` の二重引用符が入る → `html.escape(..., quote=True)`(`snap.render` がやっている)。
- 文字は右寄せにする(数字の桁が変わるので。`ralign`)。Social の緑バッジは 2桁で枠から出る → 左へ寄せて幅を詰める。
- 表は下で購入バー(y=957)で切れる。`clip(inner, top)` の `top` を下げると、上側も切れて「スクロールした」見た目になる。
- ビューアは 5MB 級。普通の `http.server` は接続が切れる → `srv.py`(スレッド版)。
- Windows で Python が日本語を print すると cp932 エラー → `PYTHONIOENCODING=utf-8`。Git Bash の `grep` は CRLF を隠すので、改行コードの確認には使えない(`.py` で書き出すときは `newline` に注意)。
- 本家の測定は、`resize_window` を 1920×1080 にした**直後**に行う(ペイン幅が変わると解除される)。終わったら `resize_window preset desktop`。
- 公式の更新ウォッチのビューア(別物。`bloxd-analysis/skin-viewer/`)や公開サイトには、この作業では触らない。保存は `bloxd-analysis/<名前>-preview/` と `UltraRank_スキン保存/` のように**更新ウォッチとは別**に置く。

## 見た目のお手本
`examples/hyper/hyperrank_16x9.png`(本家)→ `examples/ultra/*.png`(紫)→ `examples/mega/*.png`(赤)。同じ作りで、色・ロゴ・部品・数字だけが違う。

## ネームタグの印(2026-12-03 に HyperRank の新ロゴへ)
- 公式の HyperRank の名前タグの印が、稲妻(zap)から「稲妻+きらめき」の新ロゴに変わった。タグの板は、縦のグラデ(上 #62a8ff → 下 #3550e6)+上下 4px の縁(明 #a8d0ff / 暗 #2a2fae)で、印は高さ 50px の白、影は #1d2386(公式クライアントの描き方と同じ)。
- ビューア(RANKS)の hyper / ultra / mega の印は `tools/patch_hyperlogo.py` で差し替える(`python patch_hyperlogo.py <ビューア.html> ...`)。ULTRA / MEGA は hyper の色の色相を回した色違い。二重にかけても壊れない。新しいビューアを作り直したら、最後にもう一度かける(`assets/skinviewer_base.html` と `examples/` のビューアは、かけ済み)。
- ストア・Block Pass 画面のロゴ(`*_logo.svg`)は、もともと新ロゴの形なので、直す必要はなかった。

## ストアのトップ画面(bloxd.io/store)に Ultra / Mega / HyperGem を足した画面(2026-12-03)
- 作り方: `tools/build_store.py`(出したい場所に cd して実行 → `store_fanmade_p1.png`(上)/ `_p2.png`(ランクのところまでスクロール)。3840×2160)。元は `assets/store/store_orig.html`(本家ストアの HTML を JS 抜きで保存したもの)。見た目は `examples/store/`。
- 本家の HTML を取り直すとき: ブラウザで bloxd.io/store を 1920×1080 で開き、`document.documentElement.cloneNode(true)` から script/noscript/iframe を消し、`.StoreHyperRankTile canvas` を `toDataURL` の `<img>` に替え、`<base href="https://bloxd.io/">` を head の先頭に足して、`recv.py` に POST(本文は `x,`+base64)。Edge(`--headless=new --force-device-scale-factor=2 --virtual-time-budget=8000`)で、そのまま本家と同じに描ける。
- 作りは、本家の DOM を文字列で複製して色を替える方式。HyperGem の行 = SuperGems の行を複製(宝石の絵は CSS の `hue-rotate(228deg)`、背景は青緑)。Ultra / Mega の枠 = HyperRank の枠を複製し、ロゴ(base64 SVG のグラデ色)・背景・縁・ボタンの色を色相回し(Hyper の青 215° → Ultra 276° / Mega 357°)。
- 決め事(依頼どおり): HyperGem は SuperGem の3倍の価値で、パックは同じ個数、値段は 2.5 倍(.99 丸め: 12.49 / 24.99 / 49.99 / 124.99 / 249.99)。ランクの HyperGem 購入ボタンは Hyper 550 / Ultra 2,300 / Mega 3,000(SuperGem は 1,600 / 6,700 / 8,800、月額は $11.99 / $59.99 / $79.99)。Ultra / Mega に「Save 32%」は付けない(Hyper は本家のまま)。上の残高は SuperGem も HyperGem も 99,999。Block Pass タブの絵文字は付けない。スクロールバーを付ける(`.Store::-webkit-scrollbar`、`--hide-scrollbars` は使わない)。
- キャラ画像: 3つとも Arthur のタグ(レンチ+ランクの印)。Hyper は本家の雪だるまのまま(タグだけ差し替え)、Ultra / Mega は Arthur のスキン(`skin_0_12 / head_2_2 / eyebrows_3_2 / eyes_0_0`)+そのランクの全パーツ。ビューア `rank-skinviewer/skinviewer_ranks.html` で `yaw 0.42 / pitch 0.22` で撮り、bbox で切って高さ 340、470×352 の透明キャンバスの中央に置く。**画像は `object-fit: contain`(枠の形に引き伸ばさない)**。向きは右向き(Hyper の左向きに合わせようとしたが、戻してと言われた)。
- ハマりどころ: 3つのボタンを1行に収めるため、キャラの欄を 25% に狭めて `flex-wrap: nowrap`。HyperGem の値段の置き換えは `re.sub` で1回だけ(順に replace すると 19.99→49.99→124.99 と二重に替わる)。`build_store.py` を Python で書き換えると Windows で CRLF が混ざることがある(`newline=''` で読み書き)。



## 新キャラのスキンパック(コスメパック)の作り方(2026-12-04 追加)
bloxd.io/store のパック(High Society / Bee / Medieval)をお手本に、オリジナル3パック(各4キャラ)を作る。出来上がりは、ストアのバンドル欄1枚、パック詳細 3パック×3枚(上・途中・下までスクロール)、12人の一覧画像、紹介文。名前・値段は**すべて想像**。公開しない(頼まれたときだけ)。
お手本: `examples/pack/`(Sweets / Deep Sea / Samurai の完成品と `packs.json`)。

### ファイル
- `tools/pack/gen_pack_parts.py`: 12キャラの定義(`CH`)、帽子・背中の箱(`HAT` / `BACK`)、塗り(髪・目・眉・服・ズボン・靴)、灰色の人形、見本ボタン、エモート(`PEMO`)。`packs.json` を書き出す
- `tools/pack/capture_packs.js`: ポーズ付きの全身(`ch_*`)、部品サムネ(`t_*`)、顔(`face_*`)、エモート(`e_*`)を撮る
- `tools/pack/build_packs.py`: ストアと詳細の画面(`PACKS` に名前・レア度・値段・キャラ・エモート・背景)
- `tools/pack/build_lineup.py`: 12人の一覧(2160×2160)
- `tools/pack/gen_all.py`: 全部入りビューアを作り直し、最後にパックの部品を足す
- `tools/pack/partslib.py` `sheet.py`(一覧確認)。受け口と配信は `tools/recv.py` `tools/srv.py`
- `assets/pack/`: 英語版の公式ストアと詳細ページ(JS 抜きの保存。アカウント名は Arthur に置き換え済み)

### 置き方(この配置が前提)
`bloxd-analysis/` の下に、`rank-skinviewer/`(`gen_all.py` を置く)と、その兄弟の `<パック名>-preview/`(`tools/pack/` の残り+`srv.py`+`recv.py`)。`assets/pack/*.html` は `<パック名>-preview/renders/` へコピー。今回の作業フォルダは `bloxd-analysis/pack-preview/`。
フォルダ名を変えたら、`gen_all.py` の `pack-preview` も直す。`gen_pack_parts.py` は、全部入りビューアに先に入る Ultra / Mega / Gomi の内容(エモートの日本語名など)を目印に差し込むので、単独では動かない。

### 手順
1. 公式の今のパックを見て、構成を確かめる(レア度、エモート数、目や肌の欄の有無、ポーズ、プロフィール効果)。言語設定を英語にすると英語版が見られる(終わったら元に戻す)。公式が変わっていたら `assets/pack/` を保存し直し、アカウント名を消す
2. `gen_pack_parts.py` の `CH` / `HAT` / `BACK` / `PEMO`、`capture_packs.js` のキャラ名とポーズ `P`、`build_packs.py` の `PACKS` / `MOTIF`、`build_lineup.py` の `ROWS` を書き換える(キー名は4つのファイルでそろえる)
3. `rank-skinviewer/` で `python gen_all.py`
4. `capture_packs.js` を `rank-skinviewer/_capture.js` にコピー。`bloxd-analysis/` で `python <パック>/srv.py rank-skinviewer 8899`、`<パック>/` で `python recv.py renders 8895`(どちらもバックグラウンド)
5. ビルトインブラウザで `http://127.0.0.1:8899/skinviewer_ranks.html?v=N` を開き、1920×1080 にする。`javascript_tool` で `/_capture.js` を fetch して eval し、`window.__done` を短い呼び出しで何度か確認(隠れたペインは遅く、1回の呼び出しは45秒で切れる)
6. `_capture.js` を消す → `python sheet.py` で `renders/sheet.png` を見て確認 → `python build_packs.py`(数分かかる)→ `python build_lineup.py` → サーバーを止め、画面サイズを戻す
7. PNG を目で確認してから `SendUserFile` でまとめて送る。紹介文は公式のお知らせと同じ形式(見出し+3行)で、最後に「-# Fan-made concept, not an official Bloxd announcement」を入れる

### 決め事(依頼で直されたもの)
- 画面の言葉は英語。テーマは分かりやすい英語名(「忍び」より Samurai)
- **目と眉は公式と同じブロック状**。リアルにしない。公式で目を足しているのが Bee(Epic)だけだったので、新しい目は中位の1パックだけ。ほかは公式の目と眉
- 肌は公式のままでよい。ただしチョコのようなキャラは専用の肌(面取りした板チョコの四角で、チョコと分かる形に)
- 髪の上にハイライトの帯を入れない(頭を一周する線に見える)
- レア度が上のパックほど中身を増やす: Rare はエモートなし、Epic は1つ、Legendary は2つ。全パックにチャットの Profile Effect(公式の札の形: 左にはみ出す斜めの頭+暗い背景+うすい柄+名前 Arthur)
- パックの欄に並ぶ4人のポーズは**公式のパックと同じ並び**にする(独自のポーズは、一体感がないか、同じすぎると言われた)
- 詳細の欄の順: Characters, Emotes, Skin, Hat, Hair, Eyes, Back, Body, Legs, Shoes, Profile Effect(無いものは出さない)
- キャラの白いふちは細く(`outline` は 2px、一覧は `MaxFilter(7)`)
- 右上の gem は 99,999。画面に本人のアカウント名を出さない(Arthur に置き換える)
- 既存の作品のキャラをそのまま写さない。オリジナルで作る


## 動くパーツ付きのスキンパック Mythic Beasts(2026-12-04 追加)
公式の Wild Spirits のように、1キャラに1つ「動くパーツ」がある4キャラ(Ember=翼がはばたく / Ignis=炎の冠がゆらめく / Stella=たてがみが波のようにゆれる / Wisp=ランタンがゆれる)。名前・値段・数字はすべて想像。お手本: `examples/mythic/`(ストアの Characters 欄・キャラ単体の詳細 4人x2枚・4人の一覧・動きの確認画像・動くビューア `skinviewer_mythic.html`)。

**売り方の決め事(公式を確認済み)**: 公式の Wild Spirits は、プレイヤーのカスタマイズ画面では4人のセットだが、**ショップでは単体のキャラとして売っている**(ストアの Characters 欄に Kitsune / Sharky / White Fang が Legendary・Animated・1,690 gem、Teddy だけ Epic・1,350 gem で動きなし)。なのでショップ画面は**パックの枠(Bundles)にせず**、Characters 欄に単体のカードで並べる。単体ページは、タイトル+Legendary+「N Items」、札は「Animated parts」と「3D parts」、欄は Characters / Skin / Hat / Hair / Back / Body / Legs / Shoes。エモートと Profile Effect は付けない。公式は https://bloxd.io/store/wildspiritskitsune のように描画して見られる(同意ダイアログは押さずに隠す)。

### 動くパーツのしくみ(ビューア側)
- それまでビューアで動くのは尻尾(`anim:"tail"` の関節の波)だけだった。`gen_wild_parts.py` がビューアに `animAttach` を足し、ATTACH の part に `anim`(段のリスト)があれば動かす。外側の段から順に「軸へ移動 → 回す/のばす → 戻す」を掛けるので、段を重ねると翼の先やたてがみの毛先が遅れてついてくる。
- 段の指定: `ST(piv=軸(px), rot=振れ幅(度), bias=ふだんの傾き, pos=上下左右の振れ(px), scl=のびちぢみ, per=1周の秒数, ph=ずれ(0〜1), shape=sin|flap|twitch)`。パーツは `G(段, 箱…)` で作る(箱は `B(...)`。動かない箱はそのまま並べる)。
- 時刻は `window.__clock`(秒)で止められる。ストア画面用の1コマは、見映えする時刻に止めて撮る(`capture_wild.js` の `CLOCK`)。
- 向き: 胴・頭とも **+z が前、−z が後ろ**。背中のものは z=−2.4〜−3.7 に置く。**頭の後ろに髪の箱(z=−4.75)があるので、頭の高さに上げる背中のものは z<−5 に逃がす**(髪の長さ `H(..., side, back)` の back も効く)。

### Linux(クラウド)での作り方
Windows の Edge とビルトインブラウザの代わりに、Playwright の Chromium を使う。作業フォルダに `rank-skinviewer/skinviewer_ranks.html`(`examples/rank-skinviewer/` のコピー)と `mythic-preview/`(`tools/pack/` の `gen_wild_parts.py capture_wild.js build_wild.py build_lineup_wild.py shot.js partslib.py` + `renders/` に `assets/pack/*.html`)を置く。
1. `SRC=.../rank-skinviewer/skinviewer_ranks.html OUT=.../rank-skinviewer/skinviewer_mythic.html python3 gen_wild_parts.py`(部品+動き+エモートを足したビューアと `packs.json`)
2. `node capture_wild.js <ビューア> renders`(WebGL は `--use-angle=swiftshader`。受け口 recv.py / srv.py は要らない)
3. `node save_live.js https://bloxd.io/store/wildspiritskitsune renders/char_detail_en.html`(公式の単体ページを保存。ストアは `assets/pack/store_en.html`)→ `python3 build_chars.py`(ストアの Characters 欄1枚+キャラ単体 4人x2枚。`shot.js` が 3840×2160 で撮る)→ `python3 build_lineup_wild.py`。`build_wild.py`(パックの枠で見せる版)は、`build_chars.py` が部品を借りるために残してあるだけで、画面には使わない
4. 保存したストア HTML は bloxd.io の CSS・画像を読むので、ネットワークで `bloxd.io` と `cdn.bloxd.io` を許可しておく。
- **Player タブ > Characters(カスタマイズ画面)**: こちらは4人セットで並ぶ(Y2K / Spring / Astro / High Society / Bee / Medieval / Wild Spirits …、それぞれ名前と「View in Store」ボタン、未所持は鍵つき)。`node save_player.js renders/player_chars_en.html` で公式を保存し、`python3 build_player.py` で公式の Wild Spirits の枠を Mythic Beasts のセットに置き換える(依頼で、公式の Wild Spirits は画面から消した。ストアの Characters 欄でも、Kitsune / Sharky / White Fang / Teddy のカードを消して、Mythic Beasts の4人を先頭に並べている)(`examples/mythic/player_chars.png`)。右のプレイヤー像は名前の札ごと1枚の絵なので、札を描き直して Arthur にしている。公式は https://bloxd.io/store を開いて上のタブの Player を押すと見られる。
- **ポーズ(依頼で直されたもの)**: 動くパーツ付きのキャラは、公式の Wild Spirits と同じく**棒立ち**で、**動くパーツが見えるよう斜めに立たせる**(歩く・首をかしげるなどのポーズは付けない)。`capture_wild.js` の `P` に角度(yaw)を持たせてある: Ember 1.0(背中の翼)/ Ignis 0.75(頭の炎の冠)/ Stella 1.8(背中のたてがみ。後ろ寄りでないと見えない)/ Wisp 0.9(背中の竿のランタン)。新しいキャラを足すときは、候補の角度を並べて撮って、顔と動くパーツがいちばん見える角度を選ぶ。
- 公式の「Animated」(フィルムのアイコン)の札とカードの角のバッジは、公式のものをそのまま使う。画面の PNG は止めた1コマで、動きはビューアで見る。

### 集合キービジュアル(Mythic Beasts)と向きの統一(追加)
- 4人は全員同じ向き(yaw 1.1、左向きの斜め立ち)にそろえる。たてがみは後方へ張り出す形に変更して、この向きでも見えるようにした。
- 集合画像だけは向きをそろえず、全員がカメラ側を向く(中央 yaw 0、左の子は右へ、右の子は左へ少し振る。環境変数 YAWS に JSON で渡す)。両腕を横へ広げるポーズにして、キャラは大きく散らして配置する。
- 集合画像は公式の Wild Spirits のように、4人を大きく重ねて寄せる構図にする。`tools/pack/capture_art.js`(deviceScaleFactor 3 で動きのあるポーズを撮影。ポーズは環境変数 POSE に JSON で渡す)と `tools/pack/build_keyart.py`(PIL で合成)を使う。
- 出力は背景付きの `keyart_mythic.png` と、透過の `cluster_transparent.png`。
- 腕の回転は x が前後(負で前に上がる)、z が横方向。

### 動くパーツの GIF と紹介文(追加)
- 各キャラの動くパーツの GIF は `tools/pack/capture_gif.js`(コマを撮る。ネームタグは Dev + HyperRank、名前 Arthur、色は既定=白)→ `tools/pack/build_gif.py`(夕焼け背景で GIF にする)。ループの長さは翼 3.2s / 炎 3.8s / たてがみ 2.6s / ランタン 2.4s。炎の揺れの周期は 3.8s で割り切れる値(0.95 / 1.267 / 0.76)にしてあり、つなぎ目が出ない。
- 紹介文はお知らせの形(「The first batch of new cosmetics…」)をまねて、第二弾として書く。見本は `examples/mythic/announcement.txt`。

### 翼と炎の作り直し(追加)
- ドラゴンの翼: 骨(上腕→ひじ→手首→指3本)+指のあいだの膜(先がギザギザ)。膜は 1px のマスで多角形を塗って作る(`wing_side()`)。動きは、肩を軸にした Y 軸まわりの回転=「前後」に振る(上下ではない)。外側は少し遅れて曲がる。
- 炎の冠: 先細りの4段の箱を 9 本(根もとの揺れ+先の遅れで、しなる)。跳ねる火の粉の立方体は無し。色は上ほど明るく、`#rrggbbaa` の8桁で半透明にする(`partslib.Pal` が8桁の色のアルファを使う)。背景に重なる縁だけが透ける(箱どうしの重なりは不透明)。
- ネームタグはビューアが描く公式どおりの形で、帽子や炎のいちばん高いところの上に自動で上がる(`tagRise`)。
- 炎の揺れは、全部の炎が同じ周期でそろって、同じ向きへしなる(ずれは波がわたる程度)。バラバラに揺らすと変に見える。
- GIF は背景をべた塗りにして、コマごとに256色へ減色する(グラデ背景+共通パレットだと、ロゴの青いグラデや炎の色が荒れる)。
- 炎は「激しく振らない」。揺れは小さく(根もと 3° / 先 5° ほど)、高さのちらつき(伸び縮み 10%)で炎らしく見せる。
- 炎は「分かれた棒」ではなく、ひとかたまりの1つの炎にする: 根もと2段+中央とまわり6つの山を積み、全部が同じ軸でそろって揺れる(`LOBES`)。集合画像の Ignis の腕は、上げすぎない(RightArm z -125 ほど)。
- 炎の動きは本物の炎に合わせる(調べた要点): 炎は上昇する熱いガスで、その場にとどまったまま形が変わる(上へ流さない・全体を横にゆらさない)。先端の舌が伸びては、ちぎれる。根もと〜芯がいちばん明るく、先ほど暗く薄い。ゆれは速くて小さい。→ 根もと〜中段は静か、先端だけを山ごとにずらして素早く伸び縮み(`tipf`)。中央の芯は黄、外側は橙〜赤橙。
- 全身の撮影(`capture_wild.js` の `ch_*`)は deviceScaleFactor 2、カメラを引いて(翼 dist 200 / ほか 175)、翼や炎が画面の端で切れないようにする(ストア・個別ページ・プレイヤー画面に使う)。

### 天使 Seraph(Mythic)の追加 ― Infernal の反対(2026-12-05)
- 今日のストアに、悪魔の見た目の **Infernal**(Mythic / Animated / 3,520 gem)が入った(Mythic は新しい最上位のレア度。カードはピンクの光線、`StoreCharacterCardMythic` / `StoreTierLabelMythic`)。その反対の天使として **Seraph** を作った(`gen_wild_parts.py` の `angel`)。
- 見た目: 白+金のローブ、金髪、頭の上に浮かぶ金の光の輪、白い羽の翼(長い羽3段+短い羽、金の羽先)。動くところは2つ: 光の輪がふわふわ上下(1.8s)+翼がゆっくり前後にはばたく(3.6s)。Mythic なので、他の4人(1キャラ1つ)より多くした。1つにしたいときは、輪か翼の `G(...)` を静止に替える。
- 画面: `build_seraph.py`(今日のストアを `save_live.js` で保存した `store_today.html` の Infernal カードを複製して、Seraph を足す)→ `store_seraph.png`。詳細ページは `build_chars.py` の `DETAIL`(Mythic の表示・3,520)→ `char_angel*.png`。GIF は `capture_gif.js` / `build_gif.py`(`angel.gif`)。
- 値段 3,520 と Mythic は、Infernal に合わせた仮の設定(公式の値ではない)。
- Seraph は **全パーツ完全オリジナル**(Infernal と同じ): 肌(`angel_skin`: 象牙色+ほおの赤み+金の腕輪)、目と眉(`eye_img` / `brow_img` でセルを作る。`ORIGINAL_FACE`。公式のセルは使わない)、髪、帽子(光の輪)、背中(翼)、服、ズボン、靴の 9 点。詳細ページには Skin / Hair / Eyebrows / Eyes / Hat / Back / Body / Legs / Shoes が並ぶ。
- 翼は「羽」に見えるよう、1枚ずつの羽(根もと→先へ4段、中心に軸)を、長い羽→短い羽の4列で重ねた、しずく形(斜め下がいちばん長い)。

### Seraph 改良(羽・輪・衣装)
- 羽: 湾曲した羽(`feather`)を4列+肩の丸いふくらみ(4重の放射状の小羽で隙間なし)。
- 輪: `bob_st`(上下に漂う)と `spin_st`(shape='spin' で一回転)を重ねる。
- 衣装: ティアラ、側頭の羽飾り、金の肩当て、胸の紋章、金ベルト、前後のタバード。
- 羽は1枚ずつ根もとを軸にふわふわ揺れる(G([全体の羽ばたき, 羽1枚の揺れ]))。光は不透明の粒が順にきらめく+輪の内側の光輪が脈打つ(透明な板は背景と混ざって暗く見えるので使わない)。
- 今日の新作でないカード(winter2026Snowman / winter2026Jolly)は NEW バッジを外す(build_seraph.py)。
- 発光は Infernal の実物(赤い部分の色の明るさが脈打つ)に合わせる。ステージ shape='glow'(rot[0]=いちばん暗い時の明るさ0〜1)で、そのパーツの色の明るさが脈打つ(エンジンが uCM/uCol に掛ける)。粒を飛ばす表現はやらない。羽は1枚ずつ位相をずらして波のように、宝石と輪は強めに。
- Seraph の豪華化: 5本とげの冠、輪から放射する光の筋、背中の後光、胸の大きな光る核、肩/すその光る房飾り、ゆれる飾り帯。光る部品は G([..., ST(rot=(最小の明るさ,0,0), shape='glow')], ...)。
- Seraph の長髪: Cherry(姫カットの横髪)と Rin(量のある後ろ髪)を参考に、毛束ごとの G(根もとを軸にゆれ、位相をずらして波打つ)で後ろ髪7本・横髪2本・前髪3つ。公式のキャラのプレビューは https://bloxd.io/textures/charSkins/previews/character_<名前>_preview.png で見られる。
- Seraph の顔と髪の作り直し: 目は 12x10 の大きな虹彩(グラデ+ハイライト+太い上まつげ、style='angel')、眉はアーチ、前髪は fringe='part'(真ん中分けのカーテンバング+毛束のすじ)+細い前髪の毛束。後ろ髪は縞にせず幅広のなめらかな3枚(根もと濃い→毛先明るい、先は細く)。縞状に色を交互にすると三つ編みに見えるので避ける。
- 注意: 目と眉は Bloxd の公式と同じ作り(目=白+上が色+下が黒の四角、眉=1pxの直線)にする。アニメ調に描き込むと「Bloxd にない目」になって不評だった(Seraph で元に戻した)。
- Hands スロット(手の部品): ビューアに 'hands' レイヤーを足し(ATTACH の dest='LeftArm', mirror=1 で右手は鏡写し。鏡側にもアニメを掛ける)、プリセットに hands を入れる。腕の座標は肩が原点で手首が y≈-12。capture/gif の NONE に hands:'hands_none' を入れると部品が消えるので入れない。Seraph の手: 金の籠手+羽の手首飾り+光る宝石。
- 羽は 'one' 段(固定のずらし)で外・うしろへ寄せ、後ろ髪が羽に隠れないようにした。光る面は白だと暗くすると灰色になるので金色にして最小の明るさを高めにする。
- 手の部品は羽の手首飾りなし(不要と言われた)。前髪は動かさず、髪の箱(外側 z=4.75)の外 z 4.85〜 に置く(中に入れて揺らすとめり込んで消えたり出たりする)。
- Seraph の前髪は Cherry 風の姫カット: fringe='hime'(顔の中央は眉の上 y=7.4 でぱっつん、|x|>3.3 の横の毛は頬まで長く)+髪の箱の外に出した固定の前髪5房。髪の座標は 1px=約2単位(頭の y は -6.25〜9.25)なので、前髪の高さは眉(y≈7)を見て決める。
- ケープのようになめらかな動き: chain(...) は布/髪を節に分け、節 j は 0..j 番目の曲がり(継ぎ目を軸に少しずつ、位相を遅らせる)をすべて重ねて受ける。波が上から下へ伝わり、継ぎ目が割れない。後ろ髪・横髪・後ろの飾り帯(2本は同位相・同方向で同時に動く)に使う。頭の上の板(cap)を白っぽくすると「ハゲ」に見えるので髪色にする。
- Seraph: 眉なし(eyebrows_none)、目は金色。前髪は眉がない分、目の上(y≈5.9)まで下げて額の肌を見せない(額が広いと「ハゲ」に見える)。
