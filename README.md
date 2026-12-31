![book_restaurant 首圖](docs/banner.svg)

# book_restaurant

一鍵訂餐廳小幫手：在視窗選好餐廳、人數、日期、時間，程式用你平常的瀏覽器打開那家店的訂位頁，並在旁邊放一張小抄，上面寫著要選什麼、店家電話，還有一句可以直接貼給店家或照著講的話。

> 程式只開網頁和顯示小抄，不控制瀏覽器。選人數日期、填姓名電話、完成驗證、按送出都由你本人做。程式不繞過驗證，不會反覆重試搶位，也不問、不存你的姓名和電話。

有兩種用法，名單和小抄是同一份：

| 用什麼 | 怎麼開始 |
| --- | --- |
| 手機 | 用瀏覽器打開 **https://ga1ou.github.io/book_restaurant/** ，不用安裝。見[手機版](#手機版打開網址就能用)。 |
| Windows 電腦 | 下載 `book_restaurant.exe`。見[給家人用](#給家人用下載-exewindows)。 |

## 它做了什麼

![四個步驟](docs/steps.svg)

| 步驟 | 誰做 | 說明 |
| :-: | --- | --- |
| 1 | 你 | 在視窗選餐廳、人數、日期、時間，按「開始」。 |
| 2 | 程式 | 用這台電腦的預設瀏覽器（你平常點連結會打開的那個，例如 Chrome 或 Edge）打開這家店的訂位頁，並在螢幕右邊顯示小抄。小抄會一直在最上面。 |
| 3 | 你 | 照小抄在網頁上選人數、日期、時間。 |
| 4 | 你 | 填姓名、手機，照網頁指示完成驗證，檢查內容，自己按送出。 |

### 小抄長這樣

![訂位小抄](docs/cheat_sheet.png)

電話旁邊的「複製」會把號碼放進剪貼簿，到要貼的地方按 Ctrl + V 就會貼上。

小抄最下面有三個按鈕：

| 按鈕 | 按了會怎樣 |
| --- | --- |
| 上一步 | 關掉小抄，回到選餐廳的視窗，上次選的餐廳、人數、日期、時間都還在。想換一家店或改時間就按這個。剛剛打開的網頁不會自己關，不需要的話自己關掉。 |
| 看 Google 地圖 | 用瀏覽器打開這家店的 Google 地圖頁，可以看營業時間和地址。 |
| 訂好了，關閉小抄 | 關掉小抄，程式結束。 |

## 38 家店，三種情況

![38 家店，三種情況](docs/three-kinds.svg)

名單來自兩份 Google 地圖清單「AI Foodie」和「職男聚」，各 19 家。每家店收訂位的方式不一樣，程式照下表處理。inline、OpenTable、Oddle 都是餐廳租用的訂位網站，可以想成不同牌子的訂位本。

| 這家店怎麼收訂位 | 家數 | 程式打開什麼 | 小抄上有什麼 |
| --- | :-: | --- | --- |
| inline 線上訂位 | 14 | 這家店的 inline 訂位頁 | 要選的人數、日期、時間，店家電話 |
| Google 訂位 | 5 | Google 地圖裡的訂位頁 | 同上 |
| OpenTable 線上訂位 | 2 | OpenTable 訂位頁，人數、日期、時間已經帶入 | 請你核對的人數、日期、時間，店家電話 |
| 餐廳自己的網站 | 2 | 店家網站 | 要選的人數、日期、時間，店家電話 |
| Oddle 線上訂位 | 1 | 這家店的 Oddle 訂位頁 | 同上 |
| LINE 官方帳號 | 2 | 加入這家店 LINE 的網頁 | 一句可以貼給店家的話，店家電話 |
| 只能打電話 | 12 | 這家店的 Google 地圖頁，可以看營業時間 | 電話，一句照著講的話 |

| 只能打電話的店 | 用 LINE 訂的店 |
| :-: | :-: |
| ![電話訂位的小抄](docs/cheat_sheet_phone.png) | ![LINE 訂位的小抄](docs/cheat_sheet_line.png) |

### AI Foodie（19 家）

| 餐廳 | 地區 | 怎麼收訂位 | 電話 |
| --- | --- | --- | --- |
| 漫草玖零 | 台南北區 | 只能打電話 | 06-221-0939 |
| 和が家日式家庭料理 | 台南中西區 | 只能打電話 | 06-221-8818 |
| 金禾 忠義店 | 台南中西區 | inline 線上訂位 | 0977-550-899 |
| 隱炭日式炭火餐酒 Izakaya | 台北松山區 | inline 線上訂位 | 02-2577-8818 |
| 創作串燒-野崎 | 台北大安區 | inline 線上訂位 | 02-2779-0335 |
| 鳥哲 燒物專門店 | 台北士林區 | OpenTable 線上訂位 | 02-2831-0166 |
| 山男 現代居酒屋 | 台北大安區 | inline 線上訂位 | 02-2704-0200 |
| de nuit | 台北大安區 | inline 線上訂位 | 02-2700-1958 |
| Chaud Doux | 台北松山區 | inline 線上訂位 | 02-2715-5133 |
| Oie Taipei | 台北大安區 | inline 線上訂位 | 02-2711-8648 |
| Try Now Town 空中餐酒吧 | 台北中山區 | Google 訂位 | 02-8502-2666 |
| PS TAPAS 西班牙餐酒館 | 台北大安區 | inline 線上訂位 | 02-2740-9090 |
| DOMANI 義式餐廳 | 台北大安區 | inline 線上訂位 | 02-8772-3355 |
| Botega del vin | 台北大安區 | 只能打電話 | 02-2752-5330 |
| solo pasta | 台北大安區 | 只能打電話 | 02-2775-3645 |
| 小後苑 大直 | 台北中山區 | 只能打電話 | 02-8502-5657 |
| GUMGUM Beer & Wings 剛剛信義本店 | 台北信義區 | inline 線上訂位 | 02-2758-5987 |
| A Beach 101&Pizza | 台北信義區 | 餐廳自己的網站 | 02-2722-2324 |
| JUJU Spanish Gastrobar | 台北松山區 | inline 線上訂位 | 02-2579-2005 |

### 職男聚（19 家）

| 餐廳 | 地區 | 怎麼收訂位 | 電話 |
| --- | --- | --- | --- |
| 酒囊飯袋 家常菜餐廳 | 新北貢寮區 | 只能打電話 | 02-2494-1996 |
| 酒莊美食餐廳 | 新北萬里區 | 只能打電話 | 02-2492-1616 |
| 霑泊鍋物 | 台北內湖區 | OpenTable 線上訂位 | 02-2657-5208 |
| 酒酉炭火串燒居酒屋 | 台北中山區 | Google 訂位 | 02-2521-0767 |
| 陳三 Chen\*3 Bistro | 台北內湖區 | LINE 官方帳號 | 02-2796-1126 |
| 凨餐酒 Fong Bar & Kitchen | 台北大安區 | Google 訂位 | 02-2711-6377 |
| 四月餐酒館 Fuzzy April | 台北松山區 | inline 線上訂位 | 02-2720-2221 |
| 霸味薑母鴨 | 新北三重區 | 只能打電話 | 02-2987-7904 |
| Joiny Taipei 招台北餐酒館 | 台北大安區 | Google 訂位 | 02-2771-0915 |
| 雞匠串燒居酒屋 Torisho | 台北大安區 | 餐廳自己的網站 | 02-8773-8875 |
| 老主顧紅蟳薑母鴨總店 | 台北中山區 | 只能打電話 | 02-2595-2328 |
| 蔣母鴨 炭火薑母鴨專門店 | 台北中山區 | inline 線上訂位 | 02-8772-5252 |
| 巷上食璞川菜客家菜 | 台北內湖區 | 只能打電話 | 02-8752-5382 |
| 禧太炭火燒肉店 | 台北大安區 | LINE 官方帳號 | 0989-216-868 |
| 喜果屋炭火串燒 | 台北內湖區 | 只能打電話 | 02-8751-0707 |
| 柒息地串燒居酒屋 長安總店 | 台北中山區 | Google 訂位 | 02-2567-2770 |
| 老朋友小酌熱炒 | 台北大安區 | 只能打電話 | 02-2325-2656 |
| 完鍋子熱炒 | 台北松山區 | Oddle 線上訂位 | 02-8771-3603 |
| JAPOLI 義大利餐酒館 | 台北大安區 | inline 線上訂位 | 02-2731-6633 |

有四家店的小抄上會多一行提醒：

| 餐廳 | 提醒 |
| --- | --- |
| GUMGUM Beer & Wings 剛剛信義本店 | 打開的是整個品牌的訂位頁，要先在網頁上選「信義本店」。 |
| A Beach 101&Pizza | 在餐廳網站上方按「訂位」。 |
| 霑泊鍋物 | OpenTable 頁面上的店名是「陞豪火鍋」，地址相同（瑞光路188巷60號）。不放心就打電話。 |
| 雞匠串燒居酒屋 Torisho | 訂位在網頁的「線上訂位」區塊，網站會請你用 LINE 登入。 |

### 為什麼不讓程式自己填

- **人數、日期、時間**：OpenTable 的網址本來就可以帶這三樣，所以程式有帶，你只要核對。inline 沒有公開這種做法（2026-12-31 查過），程式只幫你打開頁面，要選的寫在小抄上。
- **驗證**：inline 的訂位頁有防機器人的檢查。這是網站自己的規則，程式不去繞過它，也不會自動重試搶位。
- **姓名、手機**：程式不問也不存，每次自己在網頁上輸入。
- **送出**：一定是你自己按。

## 手機版：打開網址就能用

![手機版的三個畫面](docs/phone_page.png)

手機不能執行 exe，所以另外做了一個網頁，放在 GitHub Pages（GitHub 免費幫 repo 放網頁的功能）。用手機的瀏覽器打開就能用，不用安裝：

**https://ga1ou.github.io/book_restaurant/**

| 步驟 | 誰做 | 說明 |
| :-: | --- | --- |
| 1 | 你 | 選餐廳、人數、日期、時間，按「下一步：看小抄」。 |
| 2 | 網頁 | 顯示小抄：要選什麼、店家電話、一句可以複製的話。 |
| 3 | 你 | 按最下面的大按鈕。有訂位頁的店會在新的分頁打開訂位頁；LINE 訂位的店會打開 LINE；只能打電話的店會直接撥號。 |
| 4 | 你 | 在訂位頁填姓名、手機，完成驗證，自己按送出。要再看小抄，切回原來那一頁。 |

和電腦版不一樣的地方：

| | 電腦版 exe | 手機版網頁 |
| --- | --- | --- |
| 安裝 | 下載 exe | 不用，打開網址 |
| 訂位頁什麼時候打開 | 按「開始」就打開，小抄在旁邊 | 先看小抄，再自己按「打開訂位頁」 |
| 只能打電話的店 | 給電話和一句要說的話 | 多一顆撥電話的按鈕 |
| 上次選的記在哪 | exe 旁邊的 `settings.ini` | 這支手機的瀏覽器裡 |

### 加到手機主畫面

加了之後手機桌面會多一個圖示，點下去就打開，不用再找網址。選單的名稱可能隨手機版本略有不同。

- iPhone（Safari）：按下方的分享鈕，選「加入主畫面」。
- Android（Chrome）：按右上角的「⋮」，選「加到主畫面」。

### 網頁不會把資料傳出去

- 網頁上只有餐廳名單和按鈕，沒有填姓名、電話的地方。
- 網頁被設定成只能讀自己的檔案，自己不能對外傳送任何東西。這條規則寫在 `docs/index.html` 開頭（Content-Security-Policy），由瀏覽器負責擋。
- 上次選的餐廳、人數、星期幾、時間記在手機瀏覽器裡，不會離開手機。清除瀏覽資料就沒了。
- 按鈕打開的訂位頁、LINE、Google 地圖是別人的網站，在那裡填的資料由它們各自處理。

### GitHub Pages 的設定（只要設一次）

在這個 repo 的 Settings → Pages：Source 選「Deploy from a branch」，Branch 選 `main`，按 Save。旁邊的資料夾選哪一個都可以：

| 資料夾選 | 網頁實際在哪 | 短網址 `…/book_restaurant/` |
| --- | --- | --- |
| `/ (root)`（現在的設定） | `…/book_restaurant/docs/` | 最上層的 `index.html` 會自動轉到 `docs/` |
| `/docs` | `…/book_restaurant/` | 直接就是網頁 |

注意 Settings 有兩個：這裡說的是 repo 頁面最上面那排分頁的 Settings，不是右上角頭像裡的 Settings。

## 給家人用：下載 exe（Windows）

![下載與使用](docs/get-started.svg)

不用裝 Python。電腦上有瀏覽器（Edge、Chrome 都可以）就能用。

1. 到 [Releases](../../releases/latest) 頁面下載 `book_restaurant.exe`，放進一個自己的資料夾，例如桌面上的 `book_restaurant`。
2. 按兩下。第一次會跳出藍色的「Windows 已保護您的電腦」，按「其他資訊」→「仍要執行」。這是因為 exe 沒有付費的數位簽章。
3. 在視窗選餐廳、人數、日期、時間，按「開始」。
4. 瀏覽器會打開訂位頁，照螢幕右邊的小抄一步一步做。

### 視窗長這樣

![設定視窗](docs/window.png)

| 欄位 | 可以選什麼 |
| --- | --- |
| 清單 | 全部、AI Foodie、職男聚。選了之後，「餐廳」只列那一份清單的店。 |
| 餐廳 | 38 家。下面那一行是這家店的地區、怎麼收訂位、電話。 |
| 人數 | 1 到 12 位。 |
| 時間 | 11:00 到 21:30，每半小時一格。 |
| 日期 | 今天起 60 天內，清單上有星期幾。預設是離今天最近的、上次選的那個星期幾。 |

- 選的餐廳、人數、星期幾、時間存在 exe 旁邊的 `settings.ini`，下次打開就是上次選的。
- 程式不問姓名、電話、Email，所以電腦上不會留下這些資料。
- 選錯了或想換一家，按小抄上的「上一步」回到這個視窗重選。
- 訂好之後按小抄上的「訂好了，關閉小抄」，黑色視窗也會跟著關掉。

## 用 Python 執行

不用裝任何套件，Python 3.12 內建的就夠用。

```powershell
# Choose in the window, then open the booking page with the cheat sheet
python book_restaurant.py --setup

# No window: open the booking page of the saved restaurant (uses settings.ini)
python book_restaurant.py

# A given date
python book_restaurant.py 2027/01/09 --setup

# Print the 38 restaurants and how each takes bookings
python book_restaurant.py --list
```

## 加一家店或改資料

名單在 `restaurants.py`，一家店一筆。複製一筆再改就可以，裡面要填：

| 要填的 | 說明 |
| --- | --- |
| 店名、清單、地區、電話 | 會顯示在視窗和小抄上。 |
| 怎麼收訂位 | `INLINE`、`OPENTABLE`、`GOOGLE`、`ODDLE`、`WEBSITE`、`LINE`、`PHONE` 其中一個。 |
| 訂位連結 | 只能打電話的店留空。 |
| `cid` | 這家店在 Google 地圖的編號，用來打開它的地圖頁。 |
| `hint` | 可以不填。填了會顯示在小抄第一步下面。 |

改完跑下面兩行。第一行把名單抄一份給手機版網頁用（寫到 `docs/restaurants.js`），第二行跑測試。測試會檢查每一筆有沒有填完整；忘了跑第一行，測試會失敗並提醒你。

```bash
# Copy the list to the phone page
python tools/build_web.py

# Run the tests
python -m unittest discover -s tests -v
```

推到 `main` 之後，手機版網頁過幾分鐘就是新名單。exe 要發新版才會換。

## 發布新版 exe

推一個 `v` 開頭的 tag，GitHub Actions（`.github/workflows/build-exe.yml`）就會在 Windows 上用 PyInstaller 打包，並把 `book_restaurant.exe` 和它的 SHA-256 檢查碼掛到同名的 Release。

```bash
# Publish a new exe
git tag v1.0.1
git push origin v1.0.1
```

## 預設的條件

都在 `book_restaurant.py` 開頭，有 `settings.ini` 時以它為準：

| 項目 | 預設值 | 程式裡的寫法 |
| --- | --- | --- |
| 餐廳 | 名單上第一家有訂位頁的店（金禾 忠義店） | `RESTAURANT = next(...)` |
| 人數 | 2 位 | `PARTY_SIZE = 2` |
| 星期幾 | 週六 | `DINING_WEEKDAY = 5` |
| 時間 | 19:00 | `DINING_TIME = "19:00"` |
| 人數上限 | 12 位 | `MAX_PARTY_SIZE = 12` |
| 可選天數 | 今天和之後 60 天 | `BOOKING_DAYS_AHEAD = 60` |

## 現況與已知限制

記錄日期：2026-12-31

已經實際跑過、確認可以的：

- 設定視窗和三種小抄（訂位頁、LINE、電話）都實際開過，上面的截圖就是當時的畫面。
- 小抄上的「上一步」實際按過：會回到選餐廳的視窗，上次選的餐廳、人數、時間都還在。
- GitHub Actions 打包的 `v1.1.0`：從 Releases 下載 `book_restaurant.exe`，SHA-256 檢查碼和一起發布的 `.sha256` 相同。直接執行會跳出設定視窗；按「開始」跳出小抄，再按小抄上的「上一步」會回到設定視窗。
- 名單是當天從兩份 Google 地圖清單讀到的，共 38 家。電話和訂位連結取自每家店的 Google 地圖頁面，少數取自店家自己的網站。
- OpenTable 兩家：網址帶的人數、日期、時間，網頁上確實顯示出來。
- 在瀏覽器實際打開、店名對得上的訂位連結：Google 訂位 5 家、OpenTable 2 家、Oddle 1 家、店家網站 2 家、inline 2 家（金禾 忠義店、de nuit）。
- 手機版網頁：在這台電腦上用手機大小的畫面（寬 375、高 812）實際點過。切換清單、選店、改人數日期時間、按「下一步」看小抄、按「複製」（按鈕會變成「已複製」）都正常。按「上一步」或瀏覽器的返回鍵會回到選擇畫面，選的內容還在。在小抄畫面重新整理，小抄還在。
- 手機版三種小抄（訂位頁、LINE、電話）都開過，上面那張圖就是當時的畫面。大按鈕連到的網址逐一和電腦版比對過（自動測試，38 家都比）：有訂位頁的店是同一個網址，只能打電話的店是 `tel:` 加這家店的電話。
- GitHub Pages 開了之後，在正式網址用手機大小的畫面再點了一次：38 家店都在；電話、OpenTable、LINE 三種小抄的大按鈕連到的網址正確；「複製」「上一步」和瀏覽器的返回鍵正常；直接打開小抄的網址，小抄和上次選的內容還在。網頁只讀了自己的檔案（網頁本身、樣式和三支程式），沒有連到別的地方。
- 短網址 `https://ga1ou.github.io/book_restaurant/` 會自動轉到 `…/book_restaurant/docs/` 的手機版網頁。

還沒有實際跑過的：

- 手機版沒有在真的手機上點過。撥號、跳到 LINE、訂位頁開在新的分頁、加到主畫面，都只確認了按鈕連到正確的網址。
- GitHub Pages 的資料夾改選 `/docs` 的情況沒有試過，現在用的是 `/ (root)`。
- 其餘 12 家 inline 連結沒有逐一打開核對。連續打開幾家之後，inline 會要求先通過它的人機驗證，就沒有再試。
- LINE 兩家只確認連結會通到 LINE，沒有加入，也沒有傳訊息。
- 沒有真的送出過任何一筆訂位。

已知限制：

- 只有 OpenTable 會帶入人數、日期、時間。其他訂位頁要自己在網頁上選。
- 視窗可以選 60 天內的日期，但每家店開放訂位的天數不一樣。選得到，不代表那天已經開放訂位。
- 時間清單固定是 11:00 到 21:30，不是每家店真正的營業時間。
- 名單寫在程式裡。店家換訂位網站、換電話或歇業，要改 `restaurants.py` 再發新版。
- 小抄是照你在視窗裡選的內容顯示的，它不知道網頁上實際選了什麼，送出前請自己再看一次。
- 手機版的訂位頁開在另一個分頁，小抄留在原來那一頁，要自己切回來看。
- 手機版的內容跟著 `main` 走。推上去之後 GitHub 要一兩分鐘才換成新的，瀏覽器還會把舊的網頁留最多 10 分鐘，所以手機可能晚十分鐘左右才看到新內容。重新整理可以早一點看到。

## 測試

```bash
# Run the tests (no browser needed)
python -m unittest discover -s tests -v
```

涵蓋不需要瀏覽器的部分：名單每一筆是否完整、可選的日期、設定檔的讀寫和檢查、每種店會打開哪個網址、小抄的內容、按「上一步」會回到視窗重選、程式碼裡沒有手機號碼和 Email。每次推到 `main` 或開 PR，GitHub Actions 會自動跑。

手機版網頁的測試在 `tests/test_web_page.py`：

- 網頁用的名單（`docs/restaurants.js`）和 `restaurants.py` 一樣，沒有忘記更新。
- 38 家店在網頁上會打開的網址、可選的日期、要說的那句話，和 exe 算出來的一樣。
- 網頁只載入自己的檔案，沒有任何會對外傳送資料的寫法。
- 網頁裡沒有手機號碼和 Email。

第二項要用 Node.js（在瀏覽器以外執行 JavaScript 的程式）把網頁的程式跑一遍。電腦上沒裝 Node.js 時這幾個測試會自動略過；GitHub Actions 上一定會跑。

## 檔案

```text
.
├── README.md
├── index.html                  把短網址轉到 docs/ 裡的手機版網頁
├── .nojekyll                   告訴 GitHub Pages 照原樣放檔案
├── book_restaurant.py          主程式
├── booking_window.py           設定視窗和小抄
├── restaurants.py              38 家店的名單
├── requirements-build.txt      打包 exe 才需要的套件
├── LICENSE
├── SECURITY.md
├── .gitignore
├── .github
│   ├── dependabot.yml          有新版套件時自動開 PR
│   └── workflows
│       ├── build-exe.yml       打包 exe
│       └── tests.yml           自動測試
├── docs                        手機版網頁和 README 的圖
│   ├── index.html              手機版網頁
│   ├── app.css                 網頁的樣式
│   ├── app.js                  網頁的畫面：選店、小抄、複製
│   ├── booking.js              網頁的規則：要打開哪個網址、小抄寫什麼
│   ├── restaurants.js          給網頁用的名單，由 tools/build_web.py 產生，不要手改
│   ├── app.webmanifest         加到主畫面時的名稱和圖示
│   ├── icon.svg
│   ├── icon-180.png
│   ├── icon-192.png
│   ├── icon-512.png
│   ├── .nojekyll               同上。GitHub Pages 改成只放 docs 資料夾時用得到
│   ├── phone_page.png
│   ├── banner.svg
│   ├── steps.svg
│   ├── three-kinds.svg
│   ├── get-started.svg
│   ├── window.png
│   ├── cheat_sheet.png
│   ├── cheat_sheet_phone.png
│   └── cheat_sheet_line.png
├── tools
│   └── build_web.py            把 restaurants.py 的名單抄給手機版網頁
└── tests
    ├── test_book_restaurant.py
    ├── test_web_page.py        手機版網頁的測試
    └── web_values.js           測試用：把網頁算出來的結果印出來
```

只存在你的電腦上、不進 git 的檔案：

```text
.
├── settings.ini                視窗裡上次選的餐廳、人數、星期幾、時間
└── logs
    └── book_restaurant.log     每次執行的紀錄
```
