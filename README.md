# Time Tower - Telegram game

Ek simple web game (Time Tower), jo Telegram ke andar bot se khulta hai.
Sab kuch ek hi folder me hai. Koi build step nahi, koi database nahi, koi paisa nahi.

**Ye demo hai.** Sirf play-money AGE credits. Koi real rupee nahi, koi deposit nahi,
koi withdrawal nahi, koi UPI/card nahi. Task se coins wala system abhi nahi banaya.

---

## 1. Sabse pehle: game ko bina setup dekho

`index.html` file pe **double click** karo. Browser me khul jayega.
Bas. Koi Python nahi, koi token nahi.

Phone pe dekhna ho to `index.html` phone me bhej do aur "Chrome me kholo" dabao.

Yahan tak kuch install nahi karna.

---

## 2. Telegram bot banane ke liye sirf 2 kaam tumhe karne hain

Baaki sab maine bana ke rakh diya hai. Sirf ye do cheezein main tumhare liye nahi kar sakta,
kyunki dono tumhare naam/account pe banti hain:

| # | Kaam | Kitna time | Paisa |
|---|------|-----------|-------|
| 1 | @BotFather se bot banao, token lo | 2 minute | free |
| 2 | Bot ko internet pe host karo | 10-15 minute | free |

**Token mujhe chat me mat bhejna.** Wo sirf apne paas rakhna. Neeche bataya hai kahan daalna hai.

---

## 3. Kaam 1: BotFather se token lo

1. Telegram kholo, search me `@BotFather` likho (blue tick wala, official).
2. Neeche message box me `/newbot` bhejo.
3. BotFather poochega "Alright, a new bot. How are we going to call it?" -
   koi bhi naam likho, jaise `Time Tower`.
4. Phir poochega username. Ye `bot` pe khatam hona chahiye aur unique hona chahiye,
   jaise `timetower_my_game_bot`. Pehla try reject ho jaye to thoda alag naam daal do.
5. Ab BotFather ek lambi line dega jisme `Use this token to access the HTTP API:` ke
   baad token hoga. Wo **copy** kar lo. Dikhna aisa hai:

   ```
   1234567890:AAHfk3xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

6. Wo token **kahin chat me mat paste karo**, mujhe mat bhejo. Neeche step me use karna hai.

> Token kisi ko de diya to wo tumhare bot ko control kar sakta hai. Kisi ko mat dena.
> Galti se leak ho jaye to BotFather me `/revoke` bhej ke naya le lena, bas.

---

## 4. Kaam 2: Host karo (Rasta A - recommended)

Ye rasta best hai kyunki **laptop pe kuch install nahi karna**.
Sab browser me hota hai. Bot aur game dono ek hi jagah chalte hain.

Ek baat pehle: `bot.py` khud hi game serve karta hai. Matlab
**alag se website banane ki zarurat nahi** (GitHub Pages wagerah ki bhi nahi).

### 4.1 GitHub pe files daalo (free account)

1. `github.com` kholo, `Sign up` karo. Email se account ban jayega, card nahi chahiye.
2. Login ke baad upar right me `+` dabao, `New repository` chuno.
3. `Repository name` me likho `time-tower`. `Public` hi rehne do. `Create repository` dabao.
4. Agli screen pe ek link hoga: `uploading an existing file`. Uspe click karo.
5. Ye files drag karo (folder me se):

   ```
   index.html
   bot.py
   requirements.txt
   render.yaml
   Procfile
   ```

   `token.txt` **kabhi upload mat karna**. `preview-*.png`, `test_*.js` aur `.zip` bhi
   mat daalna, zarurat nahi.
6. Neeche green `Commit changes` dabao.

### 4.2 Render pe chalao (free account)

1. `render.com` kholo, `Get Started` -> `GitHub` se sign up karo. Card nahi maangta.
2. Dashboard me upar right `New +` dabao -> `Blueprint` chuno.
3. Apna `time-tower` repo chuno -> `Connect`.
4. Render `render.yaml` padh lega aur ek box dikhayega: **BOT_TOKEN**.
   Wahan apna token paste karo (jo BotFather se mila tha). `Apply` / `Create` dabao.
5. 2-3 minute wait. Log me aisa dikhna chahiye:

   ```
   server chalu: port 10000
   webhook set: https://time-tower-xxxx.onrender.com/hook
   menu button set (Play)
   bot ready
   ```

6. Upar jo link milega (`https://time-tower-xxxx.onrender.com`) wo tumhara game ka
   address hai. Bot usi ko khud use karta hai, kuch set karne ki zarurat nahi.

`bot.py` khud hi Telegram ko webhook bata deta hai aur neeche `Play` button laga deta hai.
BotFather me `/setmenubutton` karne ki zarurat nahi.

### 4.3 Test karo

Telegram me apne naye bot ko kholo (`t.me/tumhara_bot_username`), `/start` bhejo.
`Play Time Tower` button aayega. Daba do, game Telegram ke andar khul jayega.

### 4.4 Render ke 3 sach (pehle se pata hona chahiye)

- **Free plan 15 minute baad so jata hai.** Koi na khole to. Phir jab koi kholega to
  pehli bar 30-50 second lagta hai, baad me normal. Ye Render ka rule hai, bug nahi.
- **Free plan pe mahine me 750 ghante** milte hain. Ek bot ke liye kaafi hai.
- Render free pe card nahi maangta, isliye koi paisa nahi katega.

> Render ki screen thodi badal sakti hai (wo apna design update karte rehte hain).
> Button ka naam thoda alag ho to dhundh lo: `New`, `Blueprint`, `Web Service`,
> `Environment`, `BOT_TOKEN`. Kaam wahi hai.

---

## 5. Rasta B: apne laptop se (turant, koi account nahi)

Agar aaj hi kisi ko dikhana hai aur account banana nahi hai, to laptop se chala lo.
Isme token sirf tumhare laptop ki file me jata hai.

Zarurat: Python aur cloudflared, dono free.

1. `python.org` se Python install karo. Windows pe install karte waqt
   **"Add Python to PATH"** ka box tick karna, warna command kaam nahi karega.
2. Is folder me `token.txt.example` ko copy karke naam `token.txt` kar do.
   Us file ko Notepad me kholo, neeche token paste karo, save karo.
3. `start-windows.bat` pe double click (Mac/Linux pe `bash start-mac-linux.sh`).
   Ye apne aap library install karta hai.
4. Alag window me public link banao. `cloudflared` download karo (Cloudflare ka free
   tool, account nahi chahiye), phir ye command:

   ```
   cloudflared tunnel --url http://localhost:8080
   ```

   Ye ek `https://kuch-random.trycloudflare.com` jaisa link dega.
5. Usi window ko band mat karo. Ab bot ko batao ki game kahan hai -
   `token.txt` me kuch nahi badalna, bas environment me:

   Windows:
   ```
   set WEBAPP_URL=https://kuch-random.trycloudflare.com
   set BOT_TOKEN=tumhara_token
   python bot.py
   ```

   Mac/Linux:
   ```
   WEBAPP_URL=https://kuch-random.trycloudflare.com python3 bot.py
   ```

6. Bot chalega. `/play` bhejo, button aayega.

Is raste me dhyan rakho: **laptop band hua to game band.** Cloudflare ka link har baar
naya aata hai, isliye jab bhi naya link mile, bot dobara chalao (wo khud naya webhook
set kar lega). Menu button purana reh jaye to `/play` dabao, wo naya button bhej dega.

---

## 6. Bot ke commands

| Command | Kya karta hai |
|---------|---------------|
| `/start` | game ka button + rules ka short version |
| `/play` | game ka button dobara |
| `/rules` | Normal aur Risky ke rules |
| `/about` | ye demo kya hai, kya nahi hai |
| `/help` | commands ki list |

---

## 7. Game kaise khelte hain

- **Normal** - har floor pe 3 glass, 1 cracked. Multiplier `x1.45` se `x24.86` tak.
- **Risky** - har floor pe 2 glass, 1 cracked. Multiplier `x1.94` se `x248.32` tak.
- Stake chuno (1,000 / 2,500 / 5,000 / 7,500 / 10K), `Start` dabao.
- Har sahi glass pe multiplier badhta hai.
- `Take` dabao to utna paisa pakka, round khatam.
- Cracked glass mila to poora stake gaya.
- Bust ke baad 10 second ka break.

Balance browser me (localStorage) save hota hai, server pe nahi. Matlab
doosre phone pe apna balance nahi dikhega.

---

## 8. Kuch galat ho to

**"Token nahi mila"** - `token.txt` file nahi mili. Naam bilkul `token.txt` hona chahiye,
`token.txt.txt` nahi. Ya Render me `BOT_TOKEN` set nahi hua.

**"Token galat hai"** - token poora copy nahi hua, ya `/revoke` kar diya.
BotFather se dobara copy karo.

**"Token adhura lag raha hai"** - token me `:` hona chahiye, jaise `1234567890:AAH...`.

**Bot reply nahi karta** - Render free pe soya hua hai. Bot ko `/start` bhejo, 50 second
wait karo. Ya Render ke logs kholo aur dekho kya likha hai.

**Button dabane pe "not found"** - hosting link galat hai. Render me `RENDER_EXTERNAL_URL`
apne aap aata hai; khud `WEBAPP_URL` set kiya ho to wo galat ho sakta hai, hata do.

**"Game abhi khul nahi sakta"** - bot ko public **https** link nahi mila.
Mini App sirf https pe chalta hai, `http` ya `localhost` pe nahi. Rasta A follow karo.

---

## 9. Is folder me kya hai

| File | Kya hai |
|------|---------|
| `index.html` | poora game, ek hi file. Double click karke khelo |
| `bot.py` | bot + game ka server, ek hi process |
| `requirements.txt` | jo Python libraries chahiye |
| `render.yaml` | Render pe ek click deploy ke liye |
| `Procfile` | doosri hosting (Railway/Heroku type) ke liye |
| `token.txt.example` | token kahan daalna hai, uska sample |
| `start-windows.bat` | Windows pe double click se chalu |
| `start-mac-linux.sh` | Mac/Linux pe chalu |
| `test_game.js`, `test_bot.py` | mere test, tumhe chhune ki zarurat nahi |

---

## 10. Jo abhi nahi hai (jaan bujh ke)

- **Real paisa nahi.** Deposit nahi, withdrawal nahi, UPI nahi, card nahi.
- **Task se coins nahi.** Ye system banaya nahi gaya. Jab bataoge task kya honge
  (jaise "video dekho", "daily login", "friend ko bhejo"), tab jodenge.
- **Server pe balance nahi.** Abhi balance device me hi rehta hai.
  Sabko ek jaisa balance chahiye to database jodna padega, wo alag kaam hai.
- **Admin panel nahi.** Kaun kitna khela, ye dekhne ka koi panel nahi hai.

Ye sab baad me jod sakte hain. Abhi ye sirf game dekhne ke liye hai.
