WINDOWS PAR CHALANE KE STEPS
============================

1) Ek baar install karo (Command Prompt mein):
   pip install -U "selenium>=4.11" openpyxl requests keyboard flask beautifulsoup4

   - Alag chromedriver.exe ki zaroorat nahi, Selenium khud sahi driver le leta hai.
   - Chrome latest version hona chahiye.

2) main.py ko purani main.py ki jagah rakho (usi folder mein jahan
   config.txt, input.xlsx, destinations.txt, party_names_to_skip.txt hain).
   api.py ko purani api.py ki jagah rakho.

3) Chalao:
   python api.py   -> browser mein http://localhost:5000 -> START BOT
   (ya seedha: python main.py)

   Agar Ctrl+X kaam na kare, Command Prompt ko "Run as administrator" se kholo.

4) Bot password maangega -> Chrome khulega -> login -> ebidding page.
   Page par filter lagao -> Ctrl+X dabao -> bot price bharega, Save + captcha karega.
