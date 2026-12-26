# E-Bidding Bot Fix (eye2serve SAP Fiori)

Aapke existing Windows bot (`main.py` + `api.py`) ko theek karna, taaki Chrome khulne ke baad band na ho, ebidding page khule, aur bhari hui price Save ho jaye.
Bot ka kaam wahi rahega: login → ebidding page → Ctrl+X → Excel ke hisaab se price bharna → Save → captcha.

## Who it's for
Woh vendor jo apne Windows computer par yeh bot chala ke eye2serve ebidding mein rates bharta hai.

## Problems found in the current code
1. **Chrome khulte hi band ho jata hai**: code purane Selenium ka tarika use karta hai (`executable_path`, `desired_capabilities`). Naye Selenium mein yeh hata diya gaya hai, isliye bot start hote hi crash ho jata hai.
2. **Login poora hone se pehle hi aage badh jata hai**: login link mein pehle se `#Shell-home` likha hai, isliye "login successful" turant print ho jata hai, chahe login hua ho ya nahi. Phir ebidding page bina login ke khulta hai aur fail ho jata hai.
3. **Ebidding link mein client number nahi hai**: home page `sap-client=300` use karta hai, lekin ebidding link mein yeh nahi hai, isliye page galat client par khul sakta hai.
4. **Save nahi hota**: SAP ki screen mein price type karne ke baad box se bahar nikalna (Tab) zaroori hai, tabhi value register hoti hai. Bot yeh nahi karta. Save button dhoondhne ka tarika bhi kamzor hai.
5. Ebidding par jaate waqt bot logged-in tab band kar deta hai, jo zaroori nahi.

## Core features and experience (after fix)
- Bot start hone par Chrome khulta hai aur khula rehta hai; sahi chromedriver apne aap mil jata hai (alag `chromedriver.exe` zaroori nahi).
- Login ke baad bot tab tak rukta hai jab tak home page sach mein load na ho jaye (time limit ke saath, aur clear message agar login fail ho).
- Ebidding page `sap-client=300` aur English language ke saath, usi logged-in tab mein khulta hai; page load hone ka intezaar karta hai, fail hone par dobara try karta hai.
- Ctrl+X dabane par pehle jaisa kaam: table padhna, skip list / destinations / Excel se rows match karna, price bharna.
- Har price bharne ke baad Tab dabata hai taaki SAP value accept kare.
- Save button sahi tareeke se dhoondh kar click karta hai, phir captcha hal karke "Yes" dabata hai.
- Har step par saaf messages (jaise "Ebidding page loaded", "Price filled", "Saved") taaki pata chale bot kahan ruka.

## User flow
1. `python api.py` chalao → browser mein START BOT dabao (ya seedha `main.py` chalao).
2. Bot password poochta hai → Chrome khulta hai → login → ebidding page khulta hai.
3. Aap page par zaroori filter lagao → Ctrl+X dabao.
4. Bot rows check karta hai, prices bharta hai, Save + captcha karta hai.
5. Agla round ke liye phir Ctrl+X.

## UI/UX feel
Koi naya design nahi. Wahi console messages aur wahi START BOT page; bas messages zyada saaf honge.

## Implementation phases
- **Phase 1 (abhi banega)**: upar ki 5 problems ko fix karna, `main.py` aur `api.py` ki theek ki hui files dena, aur Windows par chalane ke simple steps (kaun sa Selenium version install karna hai).
- **Phase 2**: bot ko roz chalne mein aur mazboot banana: page ke beech mein logout ho jaye to apne aap dobara login karna, aur har bid ka time aur result ek Excel log mein save karna.
- **Phase 3**: START BOT page par Stop button aur live status dikhana (kitne rows bhare, kitne Save hue).

## Assumptions
- Bot aapke Windows computer par Chrome ke saath chalta hai; latest Selenium 4 install karna hoga.
- `config.txt`, `input.xlsx`, `destinations.txt`, `party_names_to_skip.txt` ka format waisa hi rahega.
- Ebidding table ke columns ka order (order id col 3, party col 5, destination col 6, SPI col 8, price col 10) wahi hai jo code mein hai.
- Ctrl+X wala manual start rahega, jaisa aapne chuna.
- Asli SAP site par test nahi hoga (aapne sirf code fix kehna chuna); aapko apne PC par chala ke confirm karna hoga.
- Captcha service ka user aur key code mein hi hai; abhi wahi rahenge, badle nahi jayenge.
- Bot ka start password (`main.py` ke end mein) waisa hi rahega.
