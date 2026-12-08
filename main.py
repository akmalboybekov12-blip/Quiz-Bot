import logging
import os
import random
from typing import Any

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

MENU_BUTTONS = ("📚 Fanlar", "🎲 Tasodifiy fan", "📊 Natijam", "🏆 Reyting", "ℹ️ Yordam")
CHOICE_LABELS = ("A", "B", "D", "C")

# Each row is: question, correct answer, and three distractors.
QUESTION_DATA: dict[str, list[tuple[str, str, str, str, str]]] = {
    "Matematika": [
        ("12 × 8 nechaga teng?", "96", "86", "108", "92"),
        ("144 ning kvadrat ildizi nechaga teng?", "12", "14", "11", "16"),
        ("Uchburchak ichki burchaklari yig'indisi qancha?", "180°", "90°", "270°", "360°"),
        ("1/2 + 1/4 nechaga teng?", "3/4", "2/6", "1/6", "1"),
        ("5 ning kvadrati nechaga teng?", "25", "10", "15", "20"),
        ("1 kilometr necha metr?", "1000", "100", "10", "10000"),
        ("To'g'ri to'rtburchak yuzi qanday topiladi?", "Bo'yi × eni", "Bo'yi + eni", "2 × (bo'yi + eni)", "Bo'yi − eni"),
        ("x + 7 = 12 bo'lsa, x nechaga teng?", "5", "19", "7", "4"),
        ("1 soat necha daqiqa?", "60", "30", "100", "90"),
        ("3 ning kubi nechaga teng?", "27", "9", "18", "81"),
        ("Eng kichik tub son qaysi?", "2", "1", "3", "0"),
        ("25% kasr ko'rinishida qaysi?", "1/4", "1/2", "1/5", "3/4"),
        ("Aylana uzunligi formulasi qaysi?", "2πr", "πr²", "r²", "πd²"),
        ("7 × 9 nechaga teng?", "63", "56", "72", "69"),
        ("0,5 oddiy kasr ko'rinishida qaysi?", "1/2", "1/5", "5/100", "2/5"),
        ("Kvadratning barcha tomonlari qanday bo'ladi?", "Teng", "Faqat qarama-qarshi tomonlari teng", "Har xil", "Ikki tomoni teng"),
        ("2x = 18 bo'lsa, x nechaga teng?", "9", "16", "20", "8"),
        ("1 gektar necha kvadrat metr?", "10000", "1000", "100", "100000"),
        ("Eng katta ikki xonali natural son qaysi?", "99", "90", "100", "89"),
        ("6 va 8 sonlarining eng kichik umumiy karralisi qaysi?", "24", "12", "48", "14"),
    ],
    "O'zbek tili": [
        ("Ot so'z turkumi nimani bildiradi?", "Shaxs va narsaning nomini", "Harakatni", "Belgini", "Miqdorni"),
        ("Fe'l nimani bildiradi?", "Harakat va holatni", "Narsa nomini", "Belgini", "Sonni"),
        ("Sifat nimani bildiradi?", "Narsaning belgisini", "Harakatni", "Narsa nomini", "Miqdorini"),
        ("Ko'plik ma'nosini bildiruvchi qo'shimcha qaysi?", "-lar", "-chi", "-lik", "-zor"),
        ("«Men» qaysi so'z turkumiga kiradi?", "Olmosh", "Ot", "Fe'l", "Sifat"),
        ("«Chiroyli» so'zi qaysi so'z turkumi?", "Sifat", "Ot", "Fe'l", "Olmosh"),
        ("«Tez yugurdi» birikmasida ravish qaysi?", "Tez", "Yugurdi", "Birikma", "So'z"),
        ("Gapning bosh bo'laklari qaysilar?", "Ega va kesim", "Aniqlovchi va to'ldiruvchi", "Hol va aniqlovchi", "Undalma va kirish so'z"),
        ("So'roq gap oxiriga odatda qaysi belgi qo'yiladi?", "?", ".", "!", ","),
        ("«Kitoblar» so'zidagi ko'plik qo'shimchasi qaysi?", "-lar", "kitob", "-ob", "-larlar"),
        ("«O'quvchi» so'zida so'z yasovchi qo'shimcha qaysi?", "-chi", "o'quv", "-vchi", "-chiк"),
        ("Qaysi so'z turkumi predmetning sonini bildiradi?", "Son", "Sifat", "Fe'l", "Ravish"),
        ("«Va» qanday yordamchi so'z?", "Bog'lovchi", "Ko'makchi", "Yuklama", "Undov"),
        ("«Voy!» qaysi so'z turkumiga kiradi?", "Undov so'z", "Olmosh", "Son", "Ko'makchi"),
        ("Darak gap oxiriga odatda qaysi belgi qo'yiladi?", ".", "?", ":", ";"),
        ("«Yozuvchi» so'zining asos qismi qaysi?", "yoz", "chi", "uvchi", "zuvchi"),
        ("«Baland bino» birikmasida «baland» qanday vazifada?", "Aniqlovchi", "Ega", "Kesim", "Hol"),
        ("Qaysi so'z kishilik olmoshi?", "Biz", "Besh", "Baland", "Bormoq"),
        ("«Maktabga» so'zidagi jo'nalish kelishigi qo'shimchasi qaysi?", "-ga", "-da", "-dan", "-ning"),
        ("Ikki yoki undan ortiq so'zdan tuzilgan, tugallangan fikr nima?", "Gap", "Bo'g'in", "Tovush", "Qo'shimcha"),
    ],
    "Adabiyot": [
        ("«Xamsa» asarini kim yozgan?", "Alisher Navoiy", "Zahiriddin Muhammad Bobur", "Abdulla Qodiriy", "Oybek"),
        ("«O'tkan kunlar» romanining muallifi kim?", "Abdulla Qodiriy", "Cho'lpon", "Oybek", "G'afur G'ulom"),
        ("«Boburnoma» asarini kim yozgan?", "Zahiriddin Muhammad Bobur", "Alisher Navoiy", "Furqat", "Muqimiy"),
        ("«Shum bola» qissasi muallifi kim?", "G'afur G'ulom", "Oybek", "Hamid Olimjon", "Abdulla Qahhor"),
        ("«Kecha va kunduz» romanini kim yozgan?", "Cho'lpon", "Abdulla Qodiriy", "Oybek", "Hamza"),
        ("«Navoiy» tarixiy romanining muallifi kim?", "Oybek", "G'afur G'ulom", "Cho'lpon", "Pirimqul Qodirov"),
        ("«Dunyoning ishlari» qissasini kim yozgan?", "O'tkir Hoshimov", "Abdulla Qahhor", "Said Ahmad", "Erkin Vohidov"),
        ("«Sinchalak» qissasining muallifi kim?", "Abdulla Qahhor", "Oybek", "Cho'lpon", "Said Ahmad"),
        ("«Ruhlar isyoni» dostonini kim yozgan?", "Erkin Vohidov", "Abdulla Oripov", "Hamid Olimjon", "Zulfiya"),
        ("«O'zbekiston» qasidasining muallifi kim?", "Abdulla Oripov", "Erkin Vohidov", "Zulfiya", "Mirtemir"),
        ("«Alpomish» qanday xalq og'zaki ijodi janri?", "Doston", "Ertak", "Maqol", "Topishmoq"),
        ("«Yulduzli tunlar» romanini kim yozgan?", "Pirimqul Qodirov", "Oybek", "Abdulla Qodiriy", "O'tkir Hoshimov"),
        ("Zulfiya kim sifatida tanilgan?", "Shoira", "Rassom", "Bastakor", "Olim"),
        ("«Mehrobdan chayon» romanining muallifi kim?", "Abdulla Qodiriy", "Cho'lpon", "Oybek", "Hamza"),
        ("«Ufq» trilogiyasini kim yozgan?", "Said Ahmad", "G'afur G'ulom", "Abdulla Qahhor", "Pirimqul Qodirov"),
        ("«Sariq devni minib» asari muallifi kim?", "Xudoyberdi To'xtaboyev", "O'tkir Hoshimov", "Said Ahmad", "Oybek"),
        ("«Bemor» hikoyasini kim yozgan?", "Abdulla Qahhor", "Cho'lpon", "G'afur G'ulom", "Hamza"),
        ("«Qutlug' qon» romanining muallifi kim?", "Oybek", "Abdulla Qodiriy", "Said Ahmad", "Cho'lpon"),
        ("«Sen yetim emassan» she'rini kim yozgan?", "G'afur G'ulom", "Erkin Vohidov", "Abdulla Oripov", "Hamid Olimjon"),
        ("«Zarbulmasal» asarining muallifi kim?", "Gulxaniy", "Muqimiy", "Furqat", "Nodira"),
    ],
    "O'zbekiston tarixi": [
        ("O'zbekiston mustaqilligi qachon e'lon qilingan?", "1991-yil 31-avgust", "1991-yil 1-sentabr", "1990-yil 20-iyun", "1992-yil 8-dekabr"),
        ("O'zbekiston Mustaqillik kuni qaysi sana?", "1-sentabr", "31-avgust", "8-dekabr", "21-mart"),
        ("Amir Temur qaysi yilda tug'ilgan?", "1336-yil", "1405-yil", "1394-yil", "1301-yil"),
        ("Amir Temur tavallud topgan shahar qaysi?", "Kesh (Shahrisabz)", "Samarqand", "Buxoro", "Xiva"),
        ("Mirzo Ulug'bek rasadxonasi qaysi shaharda joylashgan?", "Samarqand", "Buxoro", "Toshkent", "Xiva"),
        ("Jaloliddin Manguberdi qaysi davlat hukmdori bo'lgan?", "Xorazmshohlar davlati", "Temuriylar davlati", "Qoraxoniylar davlati", "Shayboniylar davlati"),
        ("«Boburnoma» muallifi Bobur qaysi sulolaga asos solgan?", "Boburiylar", "Temuriylar", "Qoraxoniylar", "Mang'itlar"),
        ("O'zbekiston Respublikasi Konstitutsiyasi ilk bor qachon qabul qilingan?", "1992-yil 8-dekabr", "1991-yil 31-avgust", "1993-yil 1-sentabr", "1990-yil 20-iyun"),
        ("O'zbekiston poytaxti Toshkent qachondan poytaxt hisoblanadi?", "1930-yildan", "1920-yildan", "1991-yildan", "1945-yildan"),
        ("Jadidchilik harakati asosan qaysi davrda rivojlandi?", "XIX asr oxiri – XX asr boshida", "XV asr boshida", "XVII asrda", "XXI asr boshida"),
        ("Zahiriddin Muhammad Bobur qaysi yilda tug'ilgan?", "1483-yil", "1441-yil", "1501-yil", "1533-yil"),
        ("Ulug'bek rasadxonasi qaysi asrda qurilgan?", "XV asrda", "XII asrda", "XVII asrda", "XIX asrda"),
        ("Buyuk Ipak yo'li nimani bog'lagan?", "Sharq va G'arbni", "Faqat shimol va janubni", "Afrika va Antarktidani", "Faqat dengiz portlarini"),
        ("Xiva shahridagi mashhur tarixiy ichki qal'a qanday ataladi?", "Ichan qal'a", "Ark", "Registon", "Ko'kaldosh"),
        ("Samarqanddagi mashhur maydon qaysi?", "Registon", "Ichan qal'a", "Minorai Kalon", "Ark"),
        ("O'zbekiston BMTga qachon a'zo bo'lgan?", "1992-yil 2-mart", "1991-yil 1-sentabr", "1992-yil 8-dekabr", "1993-yil 10-may"),
        ("Jadid ma'rifatparvari Mahmudxo'ja Behbudiy qaysi sohada tanilgan?", "Ma'rifat va dramaturgiya", "Astronomiya", "Harbiy dengizchilik", "Me'morchilik"),
        ("Amir Temur davlatining poytaxti bo'lgan shahar qaysi?", "Samarqand", "Toshkent", "Xiva", "Qo'qon"),
        ("Qo'qon xonligi qaysi hududda shakllangan?", "Farg'ona vodiysida", "Xorazmda", "Zarafshon vodiysida", "Qoraqalpog'istonda"),
        ("O'zbekiston davlat bayrog'i qachon qabul qilingan?", "1991-yil 18-noyabr", "1992-yil 2-iyul", "1992-yil 10-dekabr", "1991-yil 31-avgust"),
    ],
    "Geografiya": [
        ("O'zbekistonning poytaxti qaysi shahar?", "Toshkent", "Samarqand", "Buxoro", "Nukus"),
        ("O'zbekiston qaysi qit'ada joylashgan?", "Osiyoda", "Yevropada", "Afrikada", "Janubiy Amerikada"),
        ("O'zbekiston nechta davlat bilan chegaradosh?", "5 ta", "4 ta", "6 ta", "3 ta"),
        ("O'zbekiston hududidan oqib o'tuvchi yirik daryolardan biri qaysi?", "Amudaryo", "Volga", "Nil", "Dunay"),
        ("O'zbekistonning eng katta cho'li qaysi?", "Qizilqum", "Sahroi Kabir", "Gobi", "Qoraqum"),
        ("Orol dengizi qaysi ikki davlat hududida joylashgan?", "O'zbekiston va Qozog'iston", "O'zbekiston va Tojikiston", "Qirg'iziston va Xitoy", "Turkmaniston va Eron"),
        ("O'zbekistonning eng baland cho'qqisi qaysi?", "Hazrati Sulton", "Beshtor", "Chimyon", "Adelung tog'i"),
        ("O'zbekistonning g'arbida qaysi davlat joylashgan?", "Turkmaniston", "Qirg'iziston", "Tojikiston", "Afg'oniston"),
        ("Farg'ona vodiysining asosiy qismlari qaysi davlatlarda?", "O'zbekiston, Qirg'iziston va Tojikiston", "O'zbekiston va Qozog'iston", "O'zbekiston va Turkmaniston", "Qirg'iziston va Xitoy"),
        ("O'zbekistonning eng yirik daryolaridan yana biri qaysi?", "Sirdaryo", "Volga", "Irtish", "Dunay"),
        ("Qoraqalpog'iston Respublikasining poytaxti qaysi?", "Nukus", "Urganch", "Xiva", "Termiz"),
        ("O'zbekiston qaysi iqlim mintaqasiga mansub?", "Keskin kontinental", "Ekvatorial", "Tropik musson", "Dengiz iqlimi"),
        ("O'zbekistonning janubida qaysi davlat joylashgan?", "Afg'oniston", "Qozog'iston", "Qirg'iziston", "Rossiya"),
        ("Zarafshon daryosi qaysi shaharlarga yaqin oqadi?", "Samarqand va Buxoro", "Nukus va Urganch", "Andijon va Namangan", "Termiz va Denov"),
        ("O'zbekistonning eng g'arbiy hududlaridan biri qaysi?", "Qoraqalpog'iston", "Andijon viloyati", "Farg'ona viloyati", "Toshkent shahri"),
        ("O'zbekiston qaysi okeanga bevosita chiqish imkoniga ega?", "Hech qaysi okeanga", "Hind okeaniga", "Tinch okeaniga", "Atlantika okeaniga"),
        ("O'zbekiston bilan Qozog'iston qaysi tomonda chegaradosh?", "Shimolda", "Janubda", "G'arbda", "Janubi-sharqda"),
        ("Chorvoq suv ombori qaysi viloyatda?", "Toshkent viloyatida", "Buxoro viloyatida", "Xorazm viloyatida", "Surxondaryo viloyatida"),
        ("O'zbekistonning janubidagi viloyatlardan biri qaysi?", "Surxondaryo", "Xorazm", "Sirdaryo", "Qoraqalpog'iston"),
        ("O'zbekiston hududining katta qismi qanday relyefga ega?", "Tekislik va cho'llar", "Muzliklar", "Tropik o'rmonlar", "Faol vulqonlar"),
    ],
    "Biologiya": [
        ("O'simliklarda fotosintez asosan qaysi organoidda kechadi?", "Xloroplastda", "Yadroda", "Mitoxondriyada", "Ribosomada"),
        ("Odam yuragi nechta kameradan iborat?", "4 ta", "2 ta", "3 ta", "5 ta"),
        ("Odam nafas olganda qaysi gazni qabul qiladi?", "Kislorod", "Karbonat angidrid", "Azot oksidi", "Vodorod"),
        ("Qonning qizil rangini beruvchi modda qaysi?", "Gemoglobin", "Insulin", "Keratin", "Melanin"),
        ("O'simlik ildizining asosiy vazifalaridan biri qaysi?", "Suv va mineral moddalarni shimish", "Urug' hosil qilish", "Changlanishni bajarish", "Yorug'likni yutish"),
        ("Tirik organizmning eng kichik tuzilish birligi nima?", "Hujayra", "To'qima", "A'zo", "Organlar sistemasi"),
        ("Odam tanasidagi eng katta a'zo qaysi?", "Teri", "Yurak", "O'pka", "Jigar"),
        ("Baliqlar asosan nima yordamida nafas oladi?", "Jabra", "O'pka", "Teri tuklari", "Traxeya"),
        ("Asalarilar o'simliklarga qanday foyda keltiradi?", "Changlatadi", "Ildiz hosil qiladi", "Urug'ni hazm qiladi", "Bargni oziqlantiradi"),
        ("Odam skeletining asosiy vazifasi qaysi?", "Tanaga tayanch va himoya berish", "Qonni tozalash", "Ovqatni hazm qilish", "Gormon ishlab chiqarish"),
        ("Qaysi qon hujayralari organizmni infeksiyalardan himoya qiladi?", "Leykotsitlar", "Eritrotsitlar", "Trombotsitlar", "Neyronlar"),
        ("Qaysi hayvon sutemizuvchilar guruhiga kiradi?", "Delfin", "Timsoh", "Baqa", "Chumchuq"),
        ("O'simlikning suv bug'latishi qanday ataladi?", "Transpiratsiya", "Fotosintez", "Changlanish", "Unish"),
        ("DNKning asosiy vazifasi nima?", "Irsiy axborotni saqlash", "Kislorod tashish", "Ovqatni parchalash", "Suvni filtrlash"),
        ("Qaysi a'zo qonni butun tanaga haydaydi?", "Yurak", "Oshqozon", "Buyrak", "Taloq"),
        ("Qo'ziqorinlar qaysi guruhga kiradi?", "Zamburug'lar", "Hayvonlar", "Sutemizuvchilar", "Yalang'och urug'lilar"),
        ("Odamda gaz almashinuvi asosan qayerda sodir bo'ladi?", "O'pka alveolalarida", "Oshqozonda", "Buyrakda", "Ingichka ichakda"),
        ("Qaysi vitamin quyosh nuri ta'sirida terida hosil bo'lishi mumkin?", "D vitamini", "C vitamini", "B12 vitamini", "K vitamini"),
        ("Bargdagi yashil pigment nima deb ataladi?", "Xlorofill", "Gemoglobin", "Melanin", "Keratin"),
        ("Oziq zanjirida o'simliklar odatda qaysi vazifani bajaradi?", "Ishlab chiqaruvchi", "Birlamchi iste'molchi", "Yirtqich", "Parchalovchi"),
    ],
    "Fizika": [
        ("Kuchning SI tizimidagi birligi nima?", "Nyuton", "Joul", "Vatt", "Paskal"),
        ("Tezlikni topish formulasi qaysi?", "Masofa / vaqt", "Massa × hajm", "Kuch / yuza", "Ish × vaqt"),
        ("Suvning normal atmosfera bosimidagi qaynash harorati qancha?", "100°C", "0°C", "50°C", "120°C"),
        ("Elektr tok kuchining birligi nima?", "Amper", "Volt", "Om", "Vatt"),
        ("Yer jismlarni qaysi kuch bilan tortadi?", "Gravitatsion kuch", "Ishqalanish kuchi", "Elastiklik kuchi", "Magnit kuchi"),
        ("Ishning fizikadagi birligi nima?", "Joul", "Nyuton", "Amper", "Kelvin"),
        ("Tovush qaysi muhitda tarqalmaydi?", "Vakuumda", "Suvda", "Havoda", "Metall ichida"),
        ("Zichlik formulasi qaysi?", "Massa / hajm", "Hajm / massa", "Kuch × masofa", "Massa × tezlik"),
        ("Yorug'lik bir jinsli muhitda qanday tarqaladi?", "To'g'ri chiziq bo'ylab", "Faqat aylana bo'ylab", "Faqat yuqoriga", "Tarqalmaydi"),
        ("Elektr kuchlanishining birligi nima?", "Volt", "Amper", "Om", "Joul"),
        ("Haroratning SI birligi nima?", "Kelvin", "Selsiy", "Farengeyt", "Paskal"),
        ("Jismning harakatini o'zgartiruvchi ta'sir nima deyiladi?", "Kuch", "Massa", "Hajm", "Zichlik"),
        ("Quvvat formulasi qaysi?", "Ish / vaqt", "Massa / hajm", "Masofa × vaqt", "Kuch / vaqt"),
        ("Elektr qarshilik birligi nima?", "Om", "Volt", "Amper", "Vatt"),
        ("Suvning muzlash harorati normal bosimda qancha?", "0°C", "100°C", "−100°C", "32°C"),
        ("Yassi ko'zgu tasvirni qanday hosil qiladi?", "Mavhum va to'g'ri", "Haqiqiy va teskari", "Haqiqiy va to'g'ri", "Tasvir hosil qilmaydi"),
        ("Atmosfera bosimini o'lchaydigan asbob qaysi?", "Barometr", "Termometr", "Ampermetr", "Dinamometr"),
        ("Jismning inertligini ifodalovchi kattalik qaysi?", "Massa", "Tezlik", "Harorat", "Bosim"),
        ("Magnitning bir xil qutblari qanday ta'sirlashadi?", "Itarishadi", "Tortishadi", "Ta'sirlashmaydi", "Erib ketadi"),
        ("Suyuqlikka botirilgan jismga yuqoriga yo'nalgan kuch nima deyiladi?", "Arximed kuchi", "Ishqalanish kuchi", "Og'irlik kuchi", "Elastiklik kuchi"),
    ],
    "Kimyo": [
        ("Suvning kimyoviy formulasi qaysi?", "H₂O", "CO₂", "O₂", "NaCl"),
        ("Kislorodning kimyoviy belgisi qaysi?", "O", "K", "C", "N"),
        ("Osh tuzining formulasi qaysi?", "NaCl", "HCl", "NaOH", "CaCO₃"),
        ("Karbonat angidridning formulasi qaysi?", "CO₂", "CO", "CaO", "CH₄"),
        ("Atom yadrosida qaysi zarralar bo'ladi?", "Proton va neytron", "Elektron va foton", "Faqat elektron", "Proton va molekula"),
        ("Kimyoviy elementning eng kichik zarrachasi nima?", "Atom", "Hujayra", "Aralashma", "Eritma"),
        ("Kislorod gazi odatda qanday rangda?", "Rangsiz", "Yashil", "Ko'k", "Qizil"),
        ("Kislota va ishqor reaksiyasi natijasida odatda nima hosil bo'ladi?", "Tuz va suv", "Faqat kislorod", "Metall va vodorod", "Shakar va suv"),
        ("Davriy jadvalni kim yaratgan?", "Dmitriy Mendeleyev", "Isaak Nyuton", "Albert Eynshteyn", "Antuan Lavuazye"),
        ("Temirning kimyoviy belgisi qaysi?", "Fe", "Te", "T", "Ir"),
        ("Vodorodning kimyoviy belgisi qaysi?", "H", "V", "O", "He"),
        ("Moddaning qattiq holatdan suyuq holatga o'tishi nima deyiladi?", "Erish", "Qotish", "Bug'lanish", "Kondensatsiya"),
        ("Havoning asosiy qismini qaysi gaz tashkil etadi?", "Azot", "Kislorod", "Karbonat angidrid", "Vodorod"),
        ("pH qiymati 7 dan kichik bo'lgan eritma qanday muhitga ega?", "Kislotali", "Ishqoriy", "Neytral", "Metallik"),
        ("Ozon molekulasida nechta kislorod atomi bor?", "3 ta", "1 ta", "2 ta", "4 ta"),
        ("Kimyoviy reaksiyada atomlar nima qiladi?", "Qayta guruhlanadi", "Yo'q bo'lib ketadi", "Yangi elementga aylanadi", "Massasini yo'qotadi"),
        ("Kalsiyning kimyoviy belgisi qaysi?", "Ca", "C", "Cl", "K"),
        ("Qaysi modda oddiy modda hisoblanadi?", "O₂", "H₂O", "NaCl", "CO₂"),
        ("Suyuq holatdan gaz holatiga o'tish qanday ataladi?", "Bug'lanish", "Kondensatsiya", "Qotish", "Erish"),
        ("Metallar odatda elektr tokini qanday o'tkazadi?", "Yaxshi o'tkazadi", "Umuman o'tkazmaydi", "Faqat gaz holida o'tkazadi", "Faqat suvda o'tkazadi"),
    ],
    "Ingliz tili": [
        ("«Kitob» so'zining inglizchasi qaysi?", "Book", "Pen", "Door", "Chair"),
        ("«Olma» so'zining inglizchasi qaysi?", "Apple", "Orange", "Grape", "Pear"),
        ("«Good morning» iborasining ma'nosi nima?", "Xayrli tong", "Xayrli tun", "Ko'rishguncha", "Rahmat"),
        ("«I am» qisqartmasi qaysi?", "I'm", "I've", "I'll", "I'd"),
        ("«Child» so'zining ko'plik shakli qaysi?", "Children", "Childs", "Childes", "Childrens"),
        ("«Go» fe'lining o'tgan zamon shakli qaysi?", "Went", "Goed", "Gone", "Going"),
        ("«Big» so'zining qarama-qarshi ma'nosi qaysi?", "Small", "Tall", "Long", "Wide"),
        ("«Water» so'zining ma'nosi nima?", "Suv", "Olov", "Havo", "Yer"),
        ("«She» olmoshi kimga nisbatan ishlatiladi?", "Ayol yoki qizga", "Erkak yoki o'g'ilga", "Buyumga", "Ko'plikdagi odamlarga"),
        ("«They» olmoshi qanday ma'noni bildiradi?", "Ular", "Men", "Sen", "U (bitta)"),
        ("«How are you?» savolining ma'nosi nima?", "Ahvolingiz qanday?", "Ismingiz nima?", "Qayerdansiz?", "Soat necha?"),
        ("«Red» qaysi rang?", "Qizil", "Ko'k", "Yashil", "Sariq"),
        ("«Monday» haftaning qaysi kuni?", "Dushanba", "Seshanba", "Juma", "Yakshanba"),
        ("«I have a pen» gapining tarjimasi qaysi?", "Menda ruchka bor", "Men ruchka sotib oldim", "Ruchka yozadi", "Uning ruchkasi bor"),
        ("«Beautiful» so'zining ma'nosi qaysi?", "Chiroyli", "Tez", "Qiyin", "Kichik"),
        ("«Can» modal fe'li ko'pincha nimani bildiradi?", "Qobiliyat yoki imkoniyatni", "O'tgan zamonni", "Ko'plikni", "Egalikni"),
        ("«House» so'zining ko'plik shakli qaysi?", "Houses", "Housen", "Housees", "Housies"),
        ("«Thank you» iborasi nimani anglatadi?", "Rahmat", "Iltimos", "Kechirasiz", "Xayr"),
        ("«Where» so'roq so'zi nimani so'raydi?", "Joyni", "Vaqtni", "Sababni", "Miqdorni"),
        ("«We are students» gapining tarjimasi qaysi?", "Biz o'quvchilarmiz", "Ular o'quvchi", "Men o'quvchiman", "Siz o'qituvchisiz"),
    ],
    "Informatika": [
        ("Kompyuterning «miyasi» deb qaysi qurilmaga aytiladi?", "Protsessor", "Monitor", "Klaviatura", "Printer"),
        ("Matn kiritish uchun asosan qaysi qurilmadan foydalaniladi?", "Klaviatura", "Monitor", "Karnay", "Skaner"),
        ("Kompyuter ekranidagi tasvirni ko'rsatuvchi qurilma qaysi?", "Monitor", "Sichqoncha", "Mikrofon", "Printer"),
        ("Ma'lumotning eng kichik o'lchov birligi qaysi?", "Bit", "Bayt", "Kilobayt", "Megabayt"),
        ("1 bayt necha bitdan iborat?", "8 bit", "4 bit", "16 bit", "10 bit"),
        ("Internet sahifalarini ko'rish uchun ishlatiladigan dastur nima?", "Brauzer", "Kalkulyator", "Arxivator", "Drayver"),
        ("Fayllarni uzoq muddat saqlash uchun qaysi qurilma ishlatiladi?", "SSD yoki qattiq disk", "Protsessor", "Operativ xotira", "Sovutgich"),
        ("Kompyuterda vaqtincha ishlatiladigan tezkor xotira nima?", "RAM", "ROM", "SSD", "DVD"),
        ("Elektron jadval dasturiga misol qaysi?", "Microsoft Excel", "Microsoft Paint", "Notepad", "VLC"),
        ("Matn muharriri dasturiga misol qaysi?", "Microsoft Word", "Excel", "PowerPoint", "Calculator"),
        ("Algoritm nima?", "Muammoni yechish uchun aniq amallar ketma-ketligi", "Kompyuterning tashqi ko'rinishi", "Faqat rasm fayli", "Internet kabeli"),
        ("Ikkilik sanoq sistemasida qaysi raqamlar ishlatiladi?", "0 va 1", "1 va 2", "0 dan 9 gacha", "A va B"),
        ("Kompyuterni zararli dasturlardan himoyalash uchun nima ishlatiladi?", "Antivirus", "Arxiv", "Brauzer", "Matn muharriri"),
        ("«.jpg» kengaytmali fayl odatda qanday fayl?", "Rasm", "Ovoz", "Matn", "Jadval"),
        ("«.mp3» kengaytmali fayl odatda nimani saqlaydi?", "Ovoz", "Video", "Rasm", "Dastur kodi"),
        ("Kompyuter sichqonchasi nima uchun ishlatiladi?", "Ko'rsatkichni boshqarish uchun", "Matnni chop etish uchun", "Ovoz yozish uchun", "Tasvirni ekranga chiqarish uchun"),
        ("Veb-manzil odatda qaysi protokol bilan boshlanishi mumkin?", "https://", "ftp:", "file:", "mailto:"),
        ("Ma'lumotni qog'ozga chiqaradigan qurilma qaysi?", "Printer", "Skaner", "Mikrofon", "Veb-kamera"),
        ("Kompyuter tarmog'i nima?", "O'zaro bog'langan qurilmalar tizimi", "Bitta klaviatura", "Matnli hujjat", "Grafik muharrir"),
        ("Kuchli parol uchun qaysi usul ma'qul?", "Harflar, raqamlar va belgilarni aralashtirish", "Faqat ismni yozish", "123456 ishlatish", "Parolni hammaga aytish"),
    ],
}


def build_question_bank() -> dict[str, list[tuple[str, tuple[str, ...], int]]]:
    bank: dict[str, list[tuple[str, tuple[str, ...], int]]] = {}
    for subject, rows in QUESTION_DATA.items():
        if len(rows) != 20:
            raise ValueError(f"{subject} fanida 20 ta savol bo'lishi kerak.")
        questions = []
        for number, (prompt, correct, wrong1, wrong2, wrong3) in enumerate(rows):
            correct_index = number % len(CHOICE_LABELS)
            choices = [wrong1, wrong2, wrong3]
            choices.insert(correct_index, correct)
            questions.append((prompt, tuple(choices), correct_index))
        bank[subject] = questions
    return bank


QUESTION_BANK = build_question_bank()
USER_SESSIONS: dict[int, dict[str, Any]] = {}
USER_BEST_SCORES: dict[int, tuple[int, str, str]] = {}


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [list(MENU_BUTTONS[:2]), list(MENU_BUTTONS[2:4]), [MENU_BUTTONS[4]]],
        resize_keyboard=True,
        input_field_placeholder="Menyudan tanlang",
    )


async def start(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    USER_SESSIONS.pop(update.effective_user.id, None)
    await update.message.reply_text(
        "Assalomu alaykum! 📚\n"
        "Fanlardan test ishlang: har bir testda 20 ta savol va 4 ta javob varianti bor.",
        reply_markup=main_menu(),
    )


async def show_subjects(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    subject_names = list(QUESTION_BANK)
    rows = [subject_names[index:index + 2] for index in range(0, len(subject_names), 2)]
    rows.append(["🏠 Bosh menyu"])
    await update.message.reply_text(
        "Test ishlash uchun fanni tanlang:",
        reply_markup=ReplyKeyboardMarkup(rows, resize_keyboard=True),
    )


async def send_question(update: Update, user_id: int) -> None:
    session = USER_SESSIONS[user_id]
    question_index = session["question_index"]
    subject = session["subject"]
    prompt, options, _ = QUESTION_BANK[subject][question_index]
    rows = [
        [
            InlineKeyboardButton(
                f"{CHOICE_LABELS[index]}) {option}",
                callback_data=f"answer:{user_id}:{question_index}:{index}",
            )
            for index, option in enumerate(options[row:row + 2], start=row)
        ]
        for row in (0, 2)
    ]
    await update.effective_message.reply_text(
        f"📘 {subject} — savol {question_index + 1}/20\n\n{prompt}",
        reply_markup=InlineKeyboardMarkup(rows),
    )


async def begin_quiz(update: Update, subject: str) -> None:
    user_id = update.effective_user.id
    USER_SESSIONS[user_id] = {"subject": subject, "question_index": 0, "score": 0}
    await update.message.reply_text(
        f"✅ {subject} testi boshlandi. Javobni A, B, D yoki C tugmasi orqali belgilang."
    )
    await send_question(update, user_id)


async def show_stats(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    best = USER_BEST_SCORES.get(update.effective_user.id)
    if best is None:
        text = "Hozircha yakunlangan testingiz yo'q. Fan tanlab testni boshlang."
    else:
        score, subject, _ = best
        text = f"🏆 Eng yaxshi natijangiz: {score}/20 ({subject})."
    await update.message.reply_text(text, reply_markup=main_menu())


async def show_leaderboard(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    if not USER_BEST_SCORES:
        text = "🏆 Reyting hozircha bo'sh. Testni yakunlab, reytingga kiring!"
    else:
        ranked_users = sorted(
            USER_BEST_SCORES.values(),
            key=lambda result: (-result[0], result[2].casefold()),
        )[:10]
        lines = ["🏆 Eng yaxshi natijalar:"]
        lines.extend(
            f"{position}. {name} — {score}/20 ({subject})"
            for position, (score, subject, name) in enumerate(ranked_users, start=1)
        )
        text = "\n".join(lines)
    await update.message.reply_text(text, reply_markup=main_menu())


async def show_help(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    await update.message.reply_text(
        "📚 Fanlar — test fanini tanlash\n"
        "🎲 Tasodifiy fan — tasodifiy fan testini boshlash\n"
        "📊 Natijam — eng yaxshi natijangiz\n"
        "🏆 Reyting — foydalanuvchilarning eng yaxshi natijalari\n"
        "/start — botni qayta boshlash\n"
        "/cancel — joriy testni bekor qilish\n\n"
        "Har bir testda 20 ta savol bor. Variantlar A, B, D, C tartibida ko'rsatiladi.",
        reply_markup=main_menu(),
    )


async def cancel_quiz(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None:
        return
    USER_SESSIONS.pop(update.effective_user.id, None)
    await update.message.reply_text("Test bekor qilindi.", reply_markup=main_menu())


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None or update.message.text is None:
        return
    text = update.message.text
    if text == MENU_BUTTONS[0]:
        await show_subjects(update, context)
    elif text == MENU_BUTTONS[1]:
        await begin_quiz(update, random.choice(tuple(QUESTION_BANK)))
    elif text == MENU_BUTTONS[2]:
        await show_stats(update, context)
    elif text == MENU_BUTTONS[3]:
        await show_leaderboard(update, context)
    elif text == MENU_BUTTONS[4]:
        await show_help(update, context)
    elif text == "🏠 Bosh menyu":
        await update.message.reply_text("Bosh menyu:", reply_markup=main_menu())
    elif text in QUESTION_BANK:
        await begin_quiz(update, text)
    else:
        await update.message.reply_text(
            "Menyudagi tugmalardan birini tanlang yoki /start buyrug'ini yuboring.",
            reply_markup=main_menu(),
        )


async def handle_answer(update: Update, _context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None or query.data is None:
        return
    parts = query.data.split(":")
    if len(parts) != 4:
        await query.answer("Bu javob tugmasi yaroqsiz.", show_alert=True)
        return
    _, user_id_text, question_text, choice_text = parts
    try:
        user_id, question_index, choice_index = (
            int(user_id_text),
            int(question_text),
            int(choice_text),
        )
    except ValueError:
        await query.answer("Bu javob tugmasi yaroqsiz.", show_alert=True)
        return

    session = USER_SESSIONS.get(user_id)
    if user_id != query.from_user.id or session is None:
        await query.answer("Bu test sizga tegishli emas yoki yakunlangan.", show_alert=True)
        return
    if session["question_index"] != question_index:
        await query.answer("Bu savolga javob berib bo'lingan.", show_alert=True)
        return

    subject = session["subject"]
    prompt, options, correct_index = QUESTION_BANK[subject][question_index]
    if not 0 <= choice_index < len(options):
        await query.answer("Javob varianti noto'g'ri.", show_alert=True)
        return

    is_correct = choice_index == correct_index
    await query.answer()
    if is_correct:
        session["score"] += 1
        feedback = "✅ To'g'ri!"
    else:
        feedback = (
            f"❌ Xato. To'g'ri javob: "
            f"{CHOICE_LABELS[correct_index]}) {options[correct_index]}"
        )
    await query.edit_message_text(
        f"{prompt}\n\n{feedback}\nNatija: {session['score']}/{question_index + 1}"
    )

    session["question_index"] += 1
    if session["question_index"] == len(QUESTION_BANK[subject]):
        score = session["score"]
        previous_best = USER_BEST_SCORES.get(user_id)
        if previous_best is None or score > previous_best[0]:
            user = query.from_user
            display_name = user.full_name or user.username or f"Foydalanuvchi {user_id}"
            USER_BEST_SCORES[user_id] = (score, subject, display_name)
        USER_SESSIONS.pop(user_id, None)
        await query.message.reply_text(
            f"🏁 Test yakunlandi!\n"
            f"Fan: {subject}\n"
            f"Natijangiz: {score}/20",
            reply_markup=main_menu(),
        )
        return
    await send_question(update, user_id)


async def log_error(_update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Telegram botda xatolik yuz berdi.", exc_info=context.error)


def main() -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "TELEGRAM_BOT_TOKEN topilmadi. BotFather tokenini muhit o'zgaruvchisiga kiriting."
        )
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("cancel", cancel_quiz))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CallbackQueryHandler(handle_answer, pattern=r"^answer:"))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    application.add_error_handler(log_error)
    application.run_polling()


if __name__ == "__main__":
    main()
