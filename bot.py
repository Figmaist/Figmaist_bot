import random
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Bu yerga BotFather bergan tokenni yozasiz
TOKEN = "8952105098:AAErCvbyPUXp89Dhq__dRxhS4thw7tuDj7o"

FOYDALANUVCHILAR_FAYLI = "foydalanuvchilar.json"

# ===== SAVOLLAR BAZASI (daraja bo'yicha) =====
SAVOLLAR = {
    "A1": [
        {
            "savol": "I ___ a student.",
            "variantlar": ["am", "is", "are", "be"],
            "togri": 0
        },
        {
            "savol": "This is ___ book.",
            "variantlar": ["a", "an", "the", "-"],
            "togri": 0
        },
        {
            "savol": "She ___ from Uzbekistan.",
            "variantlar": ["am", "is", "are", "be"],
            "togri": 1
        },
        {
            "savol": "Choose the correct word: 'House' (o'zbekcha tarjimasi)",
            "variantlar": ["Uy", "Maktab", "Mashina", "Kitob"],
            "togri": 0
        },
        {
            "savol": "We ___ happy today.",
            "variantlar": ["am", "is", "are", "be"],
            "togri": 2
        },
    ],
    "A2": [
        {
            "savol": "She ___ to school every day.",
            "variantlar": ["go", "goes", "going", "gone"],
            "togri": 1
        },
        {
            "savol": "They ___ football yesterday.",
            "variantlar": ["play", "played", "plays", "playing"],
            "togri": 1
        },
        {
            "savol": "Choose the correct word: 'Beautiful' (o'zbekcha tarjimasi)",
            "variantlar": ["Chiroyli", "Yomon", "Katta", "Kichik"],
            "togri": 0
        },
        {
            "savol": "There ___ a cat in the garden.",
            "variantlar": ["is", "are", "be", "am"],
            "togri": 0
        },
        {
            "savol": "I ___ TV at the moment.",
            "variantlar": ["watch", "watches", "am watching", "watched"],
            "togri": 2
        },
    ],
    "B1": [
        {
            "savol": "I ___ a book right now.",
            "variantlar": ["read", "reads", "am reading", "readed"],
            "togri": 2
        },
        {
            "savol": "He ___ his homework already.",
            "variantlar": ["finish", "finished", "has finished", "finishing"],
            "togri": 2
        },
        {
            "savol": "If I ___ rich, I would travel the world.",
            "variantlar": ["am", "was", "were", "be"],
            "togri": 2
        },
        {
            "savol": "Choose the correct word: 'Achieve' (o'zbekcha tarjimasi)",
            "variantlar": ["Erishmoq", "Yo'qotmoq", "Unutmoq", "Boshlamoq"],
            "togri": 0
        },
        {
            "savol": "By next year, I ___ my studies.",
            "variantlar": ["will finish", "will have finished", "finish", "finished"],
            "togri": 1
        },
    ],
    "B2": [
        {
            "savol": "I wish I ___ more time to study.",
            "variantlar": ["have", "had", "has", "having"],
            "togri": 1
        },
        {
            "savol": "The report ___ by the manager tomorrow.",
            "variantlar": ["will review", "will be reviewed", "reviews", "is reviewing"],
            "togri": 1
        },
        {
            "savol": "Choose the correct word: 'Inevitable' (o'zbekcha tarjimasi)",
            "variantlar": ["Muqarrar", "Shubhali", "Tasodifiy", "Foydali"],
            "togri": 0
        },
        {
            "savol": "Hardly ___ left when it started raining.",
            "variantlar": ["I had", "had I", "I have", "have I"],
            "togri": 1
        },
        {
            "savol": "She speaks English as ___ she were a native speaker.",
            "variantlar": ["if", "though", "as", "like"],
            "togri": 1
        },
    ],
    "C1": [
        {
            "savol": "Not only ___ late, but he also forgot the documents.",
            "variantlar": ["he was", "was he", "he is", "is he"],
            "togri": 1
        },
        {
            "savol": "Choose the correct word: 'Ambiguous' (o'zbekcha tarjimasi)",
            "variantlar": ["Noaniq", "Aniq", "Tezkor", "Sekin"],
            "togri": 0
        },
        {
            "savol": "Were it not for your help, I ___ failed.",
            "variantlar": ["would", "would have", "will", "had"],
            "togri": 1
        },
        {
            "savol": "The committee's decision was, ___, controversial.",
            "variantlar": ["nevertheless", "to say the least", "moreover", "in addition"],
            "togri": 1
        },
        {
            "savol": "Choose the correct word: 'Meticulous' (o'zbekcha tarjimasi)",
            "variantlar": ["Juda ehtiyotkor", "Beparvo", "Tez", "Sodda"],
            "togri": 0
        },
    ],
}

DARAJALAR = ["A1", "A2", "B1", "B2", "C1"]

# ===== Savollarni JSON fayldan o'qish =====
def savollarni_yukla(daraja):
    """savollar_a1.json, savollar_a2.json va hokazo fayllardan savollarni o'qiydi"""
    fayl_nomi = f"savollar_{daraja.lower()}.json"
    if os.path.exists(fayl_nomi):
        with open(fayl_nomi, "r", encoding="utf-8") as f:
            return json.load(f)
    # Agar fayl topilmasa, eski ichki ro'yxatdan foydalanamiz (zaxira)
    return SAVOLLAR.get(daraja, [])


def sozlarni_yukla(daraja):
    """sozlar_a1.json, sozlar_a2.json va hokazo fayllardan so'zlarni o'qiydi"""
    fayl_nomi = f"sozlar_{daraja.lower()}.json"
    if os.path.exists(fayl_nomi):
        with open(fayl_nomi, "r", encoding="utf-8") as f:
            return json.load(f)
    return SOZLAR.get(daraja, [])

# ===== SO'Z O'YINI UCHUN LUG'AT (daraja bo'yicha) =====
SOZLAR = {
    "A1": [
        {"soz": "House", "variantlar": ["Uy", "Mashina", "Daraxt", "Kitob"], "togri": 0},
        {"soz": "Cat", "variantlar": ["It", "Mushuk", "Sigir", "Quyon"], "togri": 1},
        {"soz": "Water", "variantlar": ["Olov", "Tosh", "Suv", "Shamol"], "togri": 2},
        {"soz": "Friend", "variantlar": ["Dushman", "Do'st", "O'qituvchi", "Shifokor"], "togri": 1},
        {"soz": "School", "variantlar": ["Maktab", "Bozor", "Bog'", "Uy"], "togri": 0},
    ],
    "A2": [
        {"soz": "Beautiful", "variantlar": ["Chiroyli", "Yomon", "Katta", "Kichik"], "togri": 0},
        {"soz": "Important", "variantlar": ["Muhim", "Oson", "Qiyin", "Zerikarli"], "togri": 0},
        {"soz": "Travel", "variantlar": ["Sayohat qilmoq", "Yashamoq", "Ishlamoq", "O'qimoq"], "togri": 0},
        {"soz": "Weather", "variantlar": ["Ob-havo", "Vaqt", "Tabiat", "Dunyo"], "togri": 0},
        {"soz": "Decide", "variantlar": ["Qaror qilmoq", "Unutmoq", "So'ramoq", "Kutmoq"], "togri": 0},
    ],
    "B1": [
        {"soz": "Achieve", "variantlar": ["Erishmoq", "Yo'qotmoq", "Unutmoq", "Boshlamoq"], "togri": 0},
        {"soz": "Opportunity", "variantlar": ["Imkoniyat", "Muammo", "Xavf", "Qiyinchilik"], "togri": 0},
        {"soz": "Challenge", "variantlar": ["Qiyinchilik", "Yengillik", "Imkoniyat", "Natija"], "togri": 0},
        {"soz": "Improve", "variantlar": ["Yaxshilamoq", "Yomonlashtirmoq", "Buzmoq", "To'xtatmoq"], "togri": 0},
        {"soz": "Habit", "variantlar": ["Odat", "Tasodif", "Xato", "Reja"], "togri": 0},
    ],
    "B2": [
        {"soz": "Inevitable", "variantlar": ["Muqarrar", "Shubhali", "Tasodifiy", "Foydali"], "togri": 0},
        {"soz": "Persuade", "variantlar": ["Ishontirmoq", "Qarshilik qilmoq", "Rad etmoq", "Unutmoq"], "togri": 0},
        {"soz": "Reluctant", "variantlar": ["Istamaydigan", "Xohlovchi", "Tayyor", "Qiziqgan"], "togri": 0},
        {"soz": "Significant", "variantlar": ["Muhim", "Kichik", "Oddiy", "Zerikarli"], "togri": 0},
        {"soz": "Consequence", "variantlar": ["Oqibat", "Sabab", "Boshlanish", "Reja"], "togri": 0},
    ],
    "C1": [
        {"soz": "Ambiguous", "variantlar": ["Noaniq", "Aniq", "Tezkor", "Sekin"], "togri": 0},
        {"soz": "Meticulous", "variantlar": ["Juda ehtiyotkor", "Beparvo", "Tez", "Sodda"], "togri": 0},
        {"soz": "Resilient", "variantlar": ["Chidamli", "Zaif", "Qo'rqoq", "Sust"], "togri": 0},
        {"soz": "Profound", "variantlar": ["Chuqur", "Yuzaki", "Oddiy", "Tez"], "togri": 0},
        {"soz": "Discrepancy", "variantlar": ["Nomuvofiqlik", "Moslik", "Tartib", "Yechim"], "togri": 0},
    ],
}

# Har bir foydalanuvchining joriy test holatini saqlash uchun (xotirada)
test_holati = {}

# Har bir foydalanuvchining joriy so'z o'yini holatini saqlash uchun (xotirada)
oyin_holati = {}

# Ro'yxatdan o'tish bosqichlarini saqlash uchun (xotirada, vaqtinchalik)
royxatdan_otish_holati = {}


# ===== Fayl bilan ishlash funksiyalari =====
def foydalanuvchilarni_yukla():
    if os.path.exists(FOYDALANUVCHILAR_FAYLI):
        with open(FOYDALANUVCHILAR_FAYLI, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def foydalanuvchilarni_saqla(malumotlar):
    with open(FOYDALANUVCHILAR_FAYLI, "w", encoding="utf-8") as f:
        json.dump(malumotlar, f, ensure_ascii=False, indent=2)


def foydalanuvchi_royxatdan_otganmi(user_id):
    malumotlar = foydalanuvchilarni_yukla()
    return str(user_id) in malumotlar


# ===== XP va Level tizimi =====
XP_HAR_LEVEL = 100  # Har levelga necha XP kerak

LEVEL_UNVONLARI = {
    1: "🌱 Yangi boshlovchi",
    2: "📖 Tirishqoq o'quvchi",
    3: "✏️ Bilimdon",
    4: "🎯 Mohir",
    5: "⭐ Yulduz o'quvchi",
    6: "🔥 Ustoz nomzodi",
    7: "💎 Olmos daraja",
    8: "👑 Til ustasi",
    9: "🚀 Super o'quvchi",
    10: "🏆 Champion",
}


def unvon_olish(level):
    if level in LEVEL_UNVONLARI:
        return LEVEL_UNVONLARI[level]
    return "🏆 Legend"


async def xp_qoshish(user_id, xp_miqdori, update, context):
    """Foydalanuvchiga XP qo'shadi, Level oshsa xabar yuboradi"""
    malumotlar = foydalanuvchilarni_yukla()
    foydalanuvchi = malumotlar[str(user_id)]

    eski_level = foydalanuvchi.get("xp", 0) // XP_HAR_LEVEL + 1
    foydalanuvchi["xp"] = foydalanuvchi.get("xp", 0) + xp_miqdori
    yangi_level = foydalanuvchi["xp"] // XP_HAR_LEVEL + 1

    foydalanuvchilarni_saqla(malumotlar)

    if yangi_level > eski_level:
        unvon = unvon_olish(yangi_level)
        matn = (
            f"🎉🎉🎉 LEVEL OSHDI! 🎉🎉🎉\n\n"
            f"Tabriklaymiz! Endi siz {yangi_level}-levelda!\n"
            f"Yangi unvon: {unvon}"
        )
        if hasattr(update, "callback_query") and update.callback_query:
            await update.callback_query.message.reply_text(matn)
        else:
            await update.message.reply_text(matn)


# ===== /start buyrug'i =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if foydalanuvchi_royxatdan_otganmi(user_id):
        malumotlar = foydalanuvchilarni_yukla()
        ism = malumotlar[str(user_id)]["ism"]
        matn = (
            f"Xush kelibsiz qaytib, {ism}!\n\n"
            "Buyruqlar:\n"
            "/test - Mini test boshlash\n"
            "/profil - Ma'lumotlaringizni ko'rish\n"
            "/help - Yordam"
        )
        await update.message.reply_text(matn)
    else:
        # Botning o'zini tanishtirishi
        tanishtirish = (
            "Assalomu alaykum! Men Figmaist botman. Meni Omonov Nurmuhammad kashf etgan. "
            "Men sizga ingliz tili o'rganishingiz davomida har xil testlar va qiziqarli "
            "savol-javoblar bilan yordam beraman.\n\n"
            "Botdan foydalanish uchun avval telefon raqamingizni tasdiqlashingiz kerak.\n\n"
            "Pastdagi tugmani bosib, raqamingizni ulashing 👇"
        )

        # Telefon raqamini so'rovchi maxsus tugma
        tugma = KeyboardButton("📱 Telefon raqamni ulashish", request_contact=True)
        keyboard = ReplyKeyboardMarkup([[tugma]], resize_keyboard=True, one_time_keyboard=True)

        royxatdan_otish_holati[user_id] = {"bosqich": "telefon"}
        await update.message.reply_text(tanishtirish, reply_markup=keyboard)


# ===== Telefon raqami (contact) qabul qilinganda =====
async def kontakt_qabul_qilindi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in royxatdan_otish_holati or royxatdan_otish_holati[user_id].get("bosqich") != "telefon":
        return

    kontakt = update.message.contact

    # Xavfsizlik: foydalanuvchi faqat O'Z raqamini yuborganligini tekshiramiz
    if kontakt.user_id != user_id:
        await update.message.reply_text(
            "Iltimos, faqat o'zingizning telefon raqamingizni ulashing.",
        )
        return

    holat = royxatdan_otish_holati[user_id]
    holat["telefon"] = kontakt.phone_number
    holat["bosqich"] = "ism"

    await update.message.reply_text(
        "✅ Telefon raqamingiz tasdiqlandi!\n\nKeling, endi siz bilan yaqindan tanishaylik.\n\nIsmingiz nima?",
        reply_markup=ReplyKeyboardRemove()
    )


# ===== Ro'yxatdan o'tish davomidagi oddiy xabarlarni qabul qilish =====
async def royxatdan_otish_xabar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    # Avval admin xabar yuborish holatini tekshiramiz
    if user_id == ADMIN_ID and user_id in admin_xabar_holati:
        await admin_xabar_yuborish(update, context)
        return

    if user_id not in royxatdan_otish_holati:
        return  # Ro'yxatdan o'tish jarayonida emas, boshqa handler ishlaydi

    holat = royxatdan_otish_holati[user_id]

    if holat["bosqich"] == "telefon":
        await update.message.reply_text(
            "Iltimos, davom etish uchun pastdagi 📱 tugmani bosib telefon raqamingizni ulashing."
        )
        return

    matn = update.message.text.strip()

    if holat["bosqich"] == "ism":
        holat["ism"] = matn
        holat["bosqich"] = "yosh"
        await update.message.reply_text(f"Tanishganimdan xursandman, {matn}!\n\nYoshingiz nechida?")

    elif holat["bosqich"] == "yosh":
        if not matn.isdigit():
            await update.message.reply_text("Iltimos, yoshingizni faqat raqam bilan yozing (masalan: 16).")
            return
        holat["yosh"] = matn
        holat["bosqich"] = "daraja"

        # Daraja tugmalarini chiqaramiz
        tugmalar = [[InlineKeyboardButton(d, callback_data=f"daraja_{d}")] for d in DARAJALAR]
        keyboard = InlineKeyboardMarkup(tugmalar)
        await update.message.reply_text(
            "Hozirda ingliz tilidan qaysi darajadasiz?",
            reply_markup=keyboard
        )


# ===== Daraja tugmasi bosilganda =====
async def daraja_tanlandi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id not in royxatdan_otish_holati:
        return

    daraja = query.data.replace("daraja_", "")
    holat = royxatdan_otish_holati[user_id]

    # Ma'lumotlarni faylga saqlaymiz
    malumotlar = foydalanuvchilarni_yukla()
    malumotlar[str(user_id)] = {
        "telefon": holat["telefon"],
        "ism": holat["ism"],
        "yosh": holat["yosh"],
        "daraja": daraja,
        "xp": 0
    }
    foydalanuvchilarni_saqla(malumotlar)
    del royxatdan_otish_holati[user_id]

    await query.edit_message_text(f"Daraja: {daraja} ✅")

    yakun_matni = (
        f"Ro'yxatdan muvaffaqiyatli o'tdingiz, {holat['ism']}!\n\n"
        f"Ism: {holat['ism']}\n"
        f"Yosh: {holat['yosh']}\n"
        f"Daraja: {daraja}\n\n"
        f"Endi sizning darajangizga ({daraja}) mos testlar tayyorlayman.\n"
        "Boshlash uchun /test buyrug'ini yozing!"
    )
    await query.message.reply_text(yakun_matni)


# ===== /profil buyrug'i =====
async def profil(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    malumotlar = foydalanuvchilarni_yukla()

    if str(user_id) not in malumotlar:
        await update.message.reply_text("Siz hali ro'yxatdan o'tmagansiz. /start yozing.")
        return

    foydalanuvchi = malumotlar[str(user_id)]
    xp = foydalanuvchi.get("xp", 0)
    level = xp // XP_HAR_LEVEL + 1
    joriy_level_xp = xp % XP_HAR_LEVEL
    keyingi_levelgacha = XP_HAR_LEVEL - joriy_level_xp
    unvon = unvon_olish(level)

    # Progress-bar chizamiz (10 bo'lakli)
    progress_toldirilgan = int((joriy_level_xp / XP_HAR_LEVEL) * 10)
    progress_bar = "🟩" * progress_toldirilgan + "⬜" * (10 - progress_toldirilgan)

    matn = (
        f"📋 Sizning profilingiz:\n\n"
        f"👤 Ism: {foydalanuvchi['ism']}\n"
        f"🎂 Yosh: {foydalanuvchi['yosh']}\n"
        f"📱 Telefon: {foydalanuvchi.get('telefon', 'kiritilmagan')}\n"
        f"📊 Daraja: {foydalanuvchi['daraja']}\n\n"
        f"🏅 Level: {level} ({unvon})\n"
        f"⚡ XP: {xp} (jami)\n"
        f"{progress_bar}\n"
        f"Keyingi levelgacha: {keyingi_levelgacha} XP"
    )
    await update.message.reply_text(matn)


# ===== /help buyrug'i =====
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Bu bot My School o'quvchilari uchun ingliz tili mashqlari beradi.\n\n"
        "/test - Darajangizga mos test boshlash\n"
        "/oyin - So'z o'yini (lug'at mashqi)\n"
        "/profil - Ma'lumotlaringizni ko'rish"
    )


# ===== /test buyrug'i - savol sonini so'rash =====
async def test_boshlash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    malumotlar = foydalanuvchilarni_yukla()

    if str(user_id) not in malumotlar:
        await update.message.reply_text("Avval ro'yxatdan o'ting. /start buyrug'ini yozing.")
        return

    tugmalar = [
        [
            InlineKeyboardButton("5 ta", callback_data="testson_5"),
            InlineKeyboardButton("10 ta", callback_data="testson_10"),
        ],
        [
            InlineKeyboardButton("20 ta", callback_data="testson_20"),
            InlineKeyboardButton("30 ta", callback_data="testson_30"),
        ],
    ]
    keyboard = InlineKeyboardMarkup(tugmalar)
    await update.message.reply_text("Nechtagacha bo'lgan test yechishni xohlaysiz?", reply_markup=keyboard)


# ===== Test soni tanlanganda - testni boshlash =====
async def test_son_tanlandi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    son = int(query.data.replace("testson_", ""))

    malumotlar = foydalanuvchilarni_yukla()
    daraja = malumotlar[str(user_id)]["daraja"]
    savollar_royxati = savollarni_yukla(daraja)

    if len(savollar_royxati) == 0:
        await query.edit_message_text("Kechirasiz, hozircha bu daraja uchun savollar tayyorlanmagan.")
        return

    # So'ralgan sondan ko'p savol bo'lmasa, mavjud bo'lganlarning hammasini olamiz
    haqiqiy_son = min(son, len(savollar_royxati))

    savollar_indeks = list(range(len(savollar_royxati)))
    random.shuffle(savollar_indeks)
    savollar_indeks = savollar_indeks[:haqiqiy_son]

    test_holati[user_id] = {
        "daraja": daraja,
        "savollar": savollar_indeks,
        "joriy": 0,
        "togri_son": 0
    }

    await query.edit_message_text(f"📚 {daraja} darajasi uchun {haqiqiy_son} ta savoldan iborat test boshlandi!")
    await savol_yubor(update, context, user_id)


# ===== Savolni yuborish (tugmalar bilan) =====
async def savol_yubor(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    holat = test_holati[user_id]
    daraja = holat["daraja"]
    savollar_royxati = savollarni_yukla(daraja)
    joriy_index = holat["savollar"][holat["joriy"]]
    savol = savollar_royxati[joriy_index]

    tugmalar = []
    harflar = ["A", "B", "C", "D"]
    for i, variant in enumerate(savol["variantlar"]):
        tugma_matni = f"{harflar[i]}) {variant}"
        tugmalar.append([InlineKeyboardButton(tugma_matni, callback_data=f"javob_{i}")])

    keyboard = InlineKeyboardMarkup(tugmalar)
    matn = f"Savol {holat['joriy'] + 1}/{len(holat['savollar'])}:\n\n{savol['savol']}"

    if update.callback_query:
        await update.callback_query.message.reply_text(matn, reply_markup=keyboard)
    else:
        await update.message.reply_text(matn, reply_markup=keyboard)


# ===== Test javobi tugmasi bosilganda =====
async def test_javob_bosildi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    if user_id not in test_holati:
        await query.message.reply_text("Iltimos avval /test buyrug'ini yuboring.")
        return

    holat = test_holati[user_id]
    daraja = holat["daraja"]
    savollar_royxati = savollarni_yukla(daraja)
    joriy_index = holat["savollar"][holat["joriy"]]
    savol = savollar_royxati[joriy_index]

    tanlangan = int(query.data.replace("javob_", ""))
    togri = savol["togri"]

    if tanlangan == togri:
        holat["togri_son"] += 1
        javob_matni = "✅ To'g'ri! +10 XP"
        await xp_qoshish(user_id, 10, update, context)
    else:
        togri_variant = savol["variantlar"][togri]
        javob_matni = f"❌ Noto'g'ri. To'g'ri javob: {togri_variant}"

    await query.edit_message_text(f"{savol['savol']}\n\n{javob_matni}")

    holat["joriy"] += 1

    if holat["joriy"] < len(holat["savollar"]):
        await savol_yubor(update, context, user_id)
    else:
        togri_son = holat["togri_son"]
        jami = len(holat["savollar"])
        natija_matni = (
            f"🎉 Test tugadi!\n\n"
            f"Daraja: {daraja}\n"
            f"Natijangiz: {togri_son}/{jami}\n\n"
            f"Qayta boshlash uchun /test yozing."
        )
        await query.message.reply_text(natija_matni)
        del test_holati[user_id]


# ===== Barcha tugma bosilishlarini yo'naltirish =====
async def callback_yonaltirish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.data.startswith("daraja_"):
        await daraja_tanlandi(update, context)
    elif query.data.startswith("testson_"):
        await test_son_tanlandi(update, context)
    elif query.data.startswith("javob_"):
        await test_javob_bosildi(update, context)
    elif query.data.startswith("oyinson_"):
        await oyin_son_tanlandi(update, context)
    elif query.data.startswith("soz_"):
        await oyin_javob_bosildi(update, context)


# ===== /oyin buyrug'i - so'z soni so'rash =====
async def oyin_boshlash(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    malumotlar = foydalanuvchilarni_yukla()

    if str(user_id) not in malumotlar:
        await update.message.reply_text("Avval ro'yxatdan o'ting. /start buyrug'ini yozing.")
        return

    tugmalar = [
        [
            InlineKeyboardButton("5 ta", callback_data="oyinson_5"),
            InlineKeyboardButton("10 ta", callback_data="oyinson_10"),
        ],
        [
            InlineKeyboardButton("20 ta", callback_data="oyinson_20"),
            InlineKeyboardButton("30 ta", callback_data="oyinson_30"),
        ],
    ]
    keyboard = InlineKeyboardMarkup(tugmalar)
    await update.message.reply_text("Nechtagacha bo'lgan so'z o'yini o'ynashni xohlaysiz?", reply_markup=keyboard)


# ===== O'yin soni tanlanganda - o'yinni boshlash =====
async def oyin_son_tanlandi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    son = int(query.data.replace("oyinson_", ""))

    malumotlar = foydalanuvchilarni_yukla()
    daraja = malumotlar[str(user_id)]["daraja"]
    sozlar_royxati = sozlarni_yukla(daraja)

    if len(sozlar_royxati) == 0:
        await query.edit_message_text("Kechirasiz, hozircha bu daraja uchun so'zlar tayyorlanmagan.")
        return

    haqiqiy_son = min(son, len(sozlar_royxati))

    sozlar_indeks = list(range(len(sozlar_royxati)))
    random.shuffle(sozlar_indeks)
    sozlar_indeks = sozlar_indeks[:haqiqiy_son]

    oyin_holati[user_id] = {
        "daraja": daraja,
        "sozlar": sozlar_indeks,
        "joriy": 0,
        "togri_son": 0
    }

    await query.edit_message_text(f"🎮 {daraja} darajasi uchun {haqiqiy_son} ta so'zdan iborat o'yin boshlandi!")
    await soz_yubor(update, context, user_id)


# ===== So'zni yuborish (tugmalar bilan) =====
async def soz_yubor(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    holat = oyin_holati[user_id]
    daraja = holat["daraja"]
    sozlar_royxati = sozlarni_yukla(daraja)
    joriy_index = holat["sozlar"][holat["joriy"]]
    soz_malumot = sozlar_royxati[joriy_index]

    # Variantlarni aralashtiramiz, lekin to'g'ri javob qaysi ekanini kuzatib boramiz
    variantlar_indeks = list(range(len(soz_malumot["variantlar"])))
    random.shuffle(variantlar_indeks)
    yangi_togri_pozitsiya = variantlar_indeks.index(soz_malumot["togri"])

    tugmalar = []
    harflar = ["A", "B", "C", "D"]
    for pozitsiya, asl_index in enumerate(variantlar_indeks):
        variant_matni = soz_malumot["variantlar"][asl_index]
        tugma_matni = f"{harflar[pozitsiya]}) {variant_matni}"
        tugmalar.append([InlineKeyboardButton(tugma_matni, callback_data=f"soz_{pozitsiya}")])

    keyboard = InlineKeyboardMarkup(tugmalar)

    # Joriy savol uchun to'g'ri pozitsiyani holatga saqlaymiz
    holat["joriy_togri_pozitsiya"] = yangi_togri_pozitsiya

    matn = f"So'z {holat['joriy'] + 1}/{len(sozlar_royxati)}:\n\n🔤 {soz_malumot['soz']}\n\nTarjimasini tanlang:"

    if update.callback_query:
        await update.callback_query.message.reply_text(matn, reply_markup=keyboard)
    else:
        await update.message.reply_text(matn, reply_markup=keyboard)


# ===== O'yin javobi tugmasi bosilganda =====
async def oyin_javob_bosildi(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    if user_id not in oyin_holati:
        await query.message.reply_text("Iltimos avval /oyin buyrug'ini yuboring.")
        return

    holat = oyin_holati[user_id]
    daraja = holat["daraja"]
    sozlar_royxati = sozlarni_yukla(daraja)
    joriy_index = holat["sozlar"][holat["joriy"]]
    soz_malumot = sozlar_royxati[joriy_index]

    tanlangan = int(query.data.replace("soz_", ""))
    togri_pozitsiya = holat["joriy_togri_pozitsiya"]

    if tanlangan == togri_pozitsiya:
        holat["togri_son"] += 1
        javob_matni = "✅ To'g'ri! +10 XP"
        await xp_qoshish(user_id, 10, update, context)
    else:
        togri_tarjima = soz_malumot["variantlar"][soz_malumot["togri"]]
        javob_matni = f"❌ Noto'g'ri. To'g'ri javob: {togri_tarjima}"

    await query.edit_message_text(f"🔤 {soz_malumot['soz']}\n\n{javob_matni}")

    holat["joriy"] += 1

    if holat["joriy"] < len(holat["sozlar"]):
        await soz_yubor(update, context, user_id)
    else:
        togri_son = holat["togri_son"]
        jami = len(holat["sozlar"])
        natija_matni = (
            f"🎉 O'yin tugadi!\n\n"
            f"Daraja: {daraja}\n"
            f"Natijangiz: {togri_son}/{jami}\n\n"
            f"Qayta boshlash uchun /oyin yozing."
        )
        await query.message.reply_text(natija_matni)
        del oyin_holati[user_id]


# ===== ADMIN PANEL =====
ADMIN_ID = 8546924734

# Admin xabar yuborish holati
admin_xabar_holati = {}


async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id != ADMIN_ID:
        await update.message.reply_text("❌ Sizda bu buyruqdan foydalanish huquqi yo'q.")
        return

    malumotlar = foydalanuvchilarni_yukla()
    jami = len(malumotlar)

    tugmalar = [
        [InlineKeyboardButton("👥 Foydalanuvchilar ro'yxati", callback_data="admin_royxat")],
        [InlineKeyboardButton("📊 Statistika", callback_data="admin_statistika")],
        [InlineKeyboardButton("📢 Barcha foydalanuvchilarga xabar", callback_data="admin_xabar")],
    ]
    keyboard = InlineKeyboardMarkup(tugmalar)

    await update.message.reply_text(
        f"🛠 Admin panel\n\n"
        f"Jami ro'yxatdan o'tganlar: {jami} ta",
        reply_markup=keyboard
    )


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if user_id != ADMIN_ID:
        await query.message.reply_text("❌ Ruxsat yo'q.")
        return

    malumotlar = foydalanuvchilarni_yukla()

    if query.data == "admin_royxat":
        if not malumotlar:
            await query.message.reply_text("Hozircha hech kim ro'yxatdan o'tmagan.")
            return

        matn = "👥 Foydalanuvchilar ro'yxati:\n\n"
        for i, (uid, info) in enumerate(malumotlar.items(), 1):
            ism = info.get("ism", "—")
            yosh = info.get("yosh", "—")
            daraja = info.get("daraja", "—")
            telefon = info.get("telefon", "—")
            xp = info.get("xp", 0)
            level = xp // 100 + 1
            matn += (
                f"{i}. {ism}\n"
                f"   📱 {telefon} | 🎂 {yosh} yosh\n"
                f"   📊 {daraja} | ⭐ Level {level} ({xp} XP)\n\n"
            )

        if len(matn) > 4096:
            for x in range(0, len(matn), 4096):
                await query.message.reply_text(matn[x:x+4096])
        else:
            await query.message.reply_text(matn)

    elif query.data == "admin_statistika":
        jami = len(malumotlar)
        darajalar = {"A1": 0, "A2": 0, "B1": 0, "B2": 0, "C1": 0}
        jami_xp = 0

        for info in malumotlar.values():
            daraja = info.get("daraja", "")
            if daraja in darajalar:
                darajalar[daraja] += 1
            jami_xp += info.get("xp", 0)

        ort_xp = jami_xp // jami if jami > 0 else 0

        matn = (
            f"📊 Bot statistikasi\n\n"
            f"👥 Jami foydalanuvchilar: {jami} ta\n"
            f"⭐ O'rtacha XP: {ort_xp}\n\n"
            f"📚 Darajalar bo'yicha:\n"
            f"  A1: {darajalar['A1']} ta\n"
            f"  A2: {darajalar['A2']} ta\n"
            f"  B1: {darajalar['B1']} ta\n"
            f"  B2: {darajalar['B2']} ta\n"
            f"  C1: {darajalar['C1']} ta\n"
        )
        await query.message.reply_text(matn)

    elif query.data == "admin_xabar":
        admin_xabar_holati[user_id] = True
        await query.message.reply_text(
            "📢 Barcha foydalanuvchilarga yuboriladigan xabarni yozing:\n\n"
            "(Bekor qilish uchun /admin yozing)"
        )


async def admin_xabar_yuborish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin xabarini barcha foydalanuvchilarga yuborish"""
    user_id = update.effective_user.id

    if user_id != ADMIN_ID or user_id not in admin_xabar_holati:
        return False

    del admin_xabar_holati[user_id]

    xabar_matni = update.message.text
    malumotlar = foydalanuvchilarni_yukla()

    if not malumotlar:
        await update.message.reply_text("Hozircha hech kim ro'yxatdan o'tmagan.")
        return True

    await update.message.reply_text(
        f"⏳ Xabar yuborilmoqda... ({len(malumotlar)} ta foydalanuvchi)"
    )

    yuborildi = 0
    yuborilmadi = 0

    for uid in malumotlar.keys():
        try:
            await context.bot.send_message(
                chat_id=int(uid),
                text=f"📢 My School xabari:\n\n{xabar_matni}"
            )
            yuborildi += 1
        except Exception:
            yuborilmadi += 1

    await update.message.reply_text(
        f"✅ Xabar yuborish tugadi!\n\n"
        f"✓ Muvaffaqiyatli: {yuborildi} ta\n"
        f"✗ Yuborilmadi: {yuborilmadi} ta\n\n"
        f"(Yuborilmaganlar botni bloklagan bo'lishi mumkin)"
    )
    return True


# ===== Botni ishga tushirish =====
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("test", test_boshlash))
app.add_handler(CommandHandler("oyin", oyin_boshlash))
app.add_handler(CommandHandler("profil", profil))
app.add_handler(CommandHandler("admin", admin_panel))
app.add_handler(CallbackQueryHandler(admin_callback, pattern="^admin_"))
app.add_handler(CallbackQueryHandler(callback_yonaltirish))
app.add_handler(MessageHandler(filters.CONTACT, kontakt_qabul_qilindi))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, royxatdan_otish_xabar))

print("Bot ishga tushdi...")
app.run_polling()