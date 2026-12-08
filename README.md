# O'zbekcha fanlar quiz boti

Telegram bot 10 ta fan bo'yicha test beradi. Har bir fan uchun 20 ta savol, har bir savolda 4 ta javob varianti (A, B, D, C) bor. Har savol uchun faqat bitta to'g'ri javob mavjud.

## Ishga tushirish

1. Python 3.10 yoki undan yangisini o'rnating.
2. Bog'liqliklarni o'rnating:

   ```powershell
   py -m pip install -r requirements.txt
   ```

3. Telegram'da [@BotFather](https://t.me/BotFather) orqali bot yarating va token oling.
4. Tokenni muhit o'zgaruvchisiga saqlang:

   ```powershell
   $env:TELEGRAM_BOT_TOKEN = "BOT_TOKENINGIZ"
   ```

5. Botni ishga tushiring:

   ```powershell
   py main.py
   ```

Bot ishlayotgan paytda `/start` yuboring. **📚 Fanlar** orqali fanni tanlang yoki **🎲 Tasodifiy fan** bilan testni tasodifiy boshlang. **🏆 Reyting** eng yaxshi 10 ta natijani ko'rsatadi. Natijalar bot ishlayotgan jarayon xotirasida saqlanadi; bot qayta ishga tushganda reyting yangidan boshlanadi.

## Fanlar

Matematika, O'zbek tili, Adabiyot, O'zbekiston tarixi, Geografiya, Biologiya, Fizika, Kimyo, Ingliz tili va Informatika.
