import asyncio
import random
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    BotCommand,
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from config import ADMIN_ID, TOKEN
from matnlar import *

dp = Dispatcher()

# Indeks konstantalar: [id, til, ism, sinf, telefon, rekord]
ID, TIL, ISM, SINF, TEL, REKORD = 0, 1, 2, 3, 4, 5

FOYDALANUVCHILAR = []
OYINLAR = []  # [id, savol_raqami, ball, togri_javob]
VAZIFALAR = []

# Foydalanuvchi tanlagan viktorina qiyinligi: {user_id: "oson" | "qiyin"}
QIYINLIK_HOLATI = {}


class Royxat(StatesGroup):
    ism = State()
    sinf = State()
    telefon = State()


class IsmOzgartirish(StatesGroup):
    ism = State()


class Kalkulyator(StatesGroup):
    misol = State()


class Adminga(StatesGroup):
    xabar = State()


def faylga_saqla():
    try:
        f = open("users.txt", "w", encoding="utf-8")
        for u in FOYDALANUVCHILAR:
            satr = f"{u[ID]}|{u[TIL]}|{u[ISM]}|{u[SINF]}|{u[TEL]}|{u[REKORD]}\n"
            f.write(satr)
        f.close()
    except Exception:
        pass


def fayldan_oqish():
    try:
        f = open("users.txt", "r", encoding="utf-8")
        for satr in f:
            qismlar = satr.strip().split("|")
            if len(qismlar) == 6:
                u = [
                    int(qismlar[0]),
                    int(qismlar[1]),
                    qismlar[2],
                    qismlar[3],
                    qismlar[4],
                    int(qismlar[5]),
                ]
                FOYDALANUVCHILAR.append(u)
        f.close()
    except Exception:
        pass


def topish(user_id):
    for u in FOYDALANUVCHILAR:
        if u[ID] == user_id:
            return u
    return None


def foydalanuvchi(user_id):
    u = topish(user_id)
    if u is None:
        u = [user_id, 0, "", "", "", 0]
        FOYDALANUVCHILAR.append(u)
        faylga_saqla()
    return u


def royxatdan_otgan(u):
    if u[TEL] != "":
        return True
    return False


def til_klaviaturasi():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=TIL_NOMLARI[0], callback_data="til_0"),
                InlineKeyboardButton(text=TIL_NOMLARI[1], callback_data="til_1"),
                InlineKeyboardButton(text=TIL_NOMLARI[2], callback_data="til_2"),
            ]
        ]
    )


def sinf_klaviaturasi():
    qator1 = []
    qator2 = []
    for s in range(5, 12):
        tugma = InlineKeyboardButton(text=f"{s}-sinf", callback_data=f"sinf_{s}")
        if s <= 8:
            qator1.append(tugma)
        else:
            qator2.append(tugma)
    return InlineKeyboardMarkup(inline_keyboard=[qator1, qator2])


def telefon_klaviaturasi(t):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=TEL_TUGMA[t], request_contact=True)]],
        resize_keyboard=True,
    )


def asosiy_menyu(t):
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=TUGMA_JADVAL[t]), KeyboardButton(text=TUGMA_VAZIFA[t])],
            [KeyboardButton(text=TUGMA_VIKTORINA[t]), KeyboardButton(text=TUGMA_REYTING[t])],
            [KeyboardButton(text=TUGMA_KALKULYATOR[t]), KeyboardButton(text=TUGMA_MASLAHAT[t])],
            [KeyboardButton(text=TUGMA_PROFIL[t]), KeyboardButton(text=TUGMA_SOZLAMALAR[t])],
            [KeyboardButton(text=TUGMA_ADMIN[t]), KeyboardButton(text=TUGMA_YORDAM[t])],
        ],
        resize_keyboard=True,
    )


def sozlama_inline(t):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=SOZLAMA_TIL_TUGMA[t], callback_data="sozlama_til")],
            [InlineKeyboardButton(text=SOZLAMA_ISM_TUGMA[t], callback_data="sozlama_ism")],
        ]
    )


def kun_inline(t):
    kunlar = KUN_NOMLARI[t]
    qatorlar = []
    for i in range(0, 6, 2):
        qatorlar.append(
            [
                InlineKeyboardButton(text=kunlar[i], callback_data=f"kun_{i}"),
                InlineKeyboardButton(text=kunlar[i + 1], callback_data=f"kun_{i + 1}"),
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


def qiyinlik_inline(t):
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=OSON_TUGMA[t], callback_data="qiyinlik_oson"),
                InlineKeyboardButton(text=QIYIN_TUGMA[t], callback_data="qiyinlik_qiyin"),
            ]
        ]
    )


def oyin_topish(user_id):
    for g in OYINLAR:
        if g[0] == user_id:
            return g
    return None


def savol_yaratish(user_id, t):
    daraja = QIYINLIK_HOLATI.get(user_id, "oson")
    if daraja == "qiyin":
        a = random.randint(10, 50)
        b = random.randint(10, 50)
    else:
        a = random.randint(2, 12)
        b = random.randint(2, 12)

    amal = random.choice(["+", "-", "x"])
    if amal == "+":
        togri = a + b
    else:
        if amal == "-":
            togri = a - b
        else:
            togri = a * b

    variantlar = [togri]
    while len(variantlar) < 4:
        nomzod = togri + random.randint(-6, 6)
        if nomzod not in variantlar:
            variantlar.append(nomzod)
    random.shuffle(variantlar)

    g = oyin_topish(user_id)
    if g is None:
        g = [user_id, 1, 0, togri]
        OYINLAR.append(g)
    else:
        g[1] = g[1] + 1
        g[3] = togri

    tugmalar = []
    for v in variantlar:
        tugmalar.append(InlineKeyboardButton(text=str(v), callback_data=f"javob_{v}"))

    klaviatura = InlineKeyboardMarkup(
        inline_keyboard=[tugmalar[:2], tugmalar[2:]]
    )
    matn = SAVOL_MATNI[t].format(g[1], f"{a} {amal} {b}")
    return matn, klaviatura


# --- UMUMIY BUYRUQLAR (holatlardan yuqorida) ---

@dp.message(Command("bekor"))
async def bekor_qilish(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    await state.clear()
    if royxatdan_otgan(u):
        await message.answer(BEKOR_QILINDI[t], reply_markup=asosiy_menyu(t))
    else:
        await message.answer(BEKOR_QILINDI[t])


@dp.message(Command("help"))
async def help_buyruq(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(YORDAM_MATNI[u[TIL]])


@dp.message(F.text.in_(TUGMA_YORDAM))
async def help_tugma(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(YORDAM_MATNI[u[TIL]])


@dp.message(CommandStart())
async def start_buyruq(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if royxatdan_otgan(u):
        await message.answer(SALOM_MENYU[t].format(u[ISM]), reply_markup=asosiy_menyu(t))
    else:
        await message.answer(TIL_TANLASH[t], reply_markup=til_klaviaturasi())


@dp.message(Command("til"))
async def til_buyruq(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    await message.answer(TIL_TANLASH[u[TIL]], reply_markup=til_klaviaturasi())


@dp.message(Command("profil"))
async def profil_buyruq(message: Message, state: FSMContext):
    await state.clear()
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(u):
        await message.answer(AVVAL_ROYHAT[t])
    else:
        matn = PROFIL_MATNI[t].format(u[ISM], u[SINF], u[TEL], u[REKORD], TIL_NOMLARI[t])
        await message.answer(matn, reply_markup=sozlama_inline(t))


# --- ADMIN BUYRUQLARI ---

@dp.message(Command("statistika"))
async def statistika_buyruq(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
    else:
        jami = len(FOYDALANUVCHILAR)
        royxat_soni = 0
        uz_soni = 0
        ru_soni = 0
        en_soni = 0
        for f in FOYDALANUVCHILAR:
            if royxatdan_otgan(f):
                royxat_soni = royxat_soni + 1
            if f[TIL] == 0:
                uz_soni = uz_soni + 1
            else:
                if f[TIL] == 1:
                    ru_soni = ru_soni + 1
                else:
                    en_soni = en_soni + 1
        matn = STATISTIKA_MATNI[t].format(
            jami, royxat_soni, uz_soni, ru_soni, en_soni, len(VAZIFALAR)
        )
        await message.answer(matn)


@dp.message(Command("vazifa"))
async def vazifa_qoshish(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
    else:
        if command.args is None or command.args.strip() == "":
            await message.answer("Yozilishi: /vazifa matn")
        else:
            VAZIFALAR.append(command.args.strip())
            await message.answer(VAZIFA_QOSHILDI[t].format(len(VAZIFALAR)))


@dp.message(Command("tozala"))
async def vazifa_tozalash(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
    else:
        VAZIFALAR.clear()
        await message.answer(VAZIFA_TOZALANDI[t])


@dp.message(Command("elon"))
async def elon_yuborish(message: Message, command: CommandObject):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.from_user.id != ADMIN_ID:
        await message.answer(FAQAT_ADMIN[t])
    else:
        if command.args is None or command.args.strip() == "":
            await message.answer("Yozilishi: /elon matn")
        else:
            yuborildi = 0
            for f in FOYDALANUVCHILAR:
                if royxatdan_otgan(f):
                    try:
                        await message.bot.send_message(f[ID], command.args.strip())
                        yuborildi = yuborildi + 1
                    except Exception:
                        pass
            await message.answer(ELON_YAKUNI[t].format(yuborildi))


# --- INLINE CALLBACK HANDLERLAR ---

@dp.callback_query(F.data.in_(("til_0", "til_1", "til_2")))
async def til_tanlandi(callback: CallbackQuery, state: FSMContext):
    tanlov = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    u[TIL] = tanlov
    faylga_saqla()

    await callback.answer()
    await callback.message.edit_text(TIL_SAQLANDI[tanlov])

    if royxatdan_otgan(u):
        await callback.message.answer(ASOSIY_MENYU_QAYTDI[tanlov], reply_markup=asosiy_menyu(tanlov))
    else:
        await state.set_state(Royxat.ism)
        await callback.message.answer(ISM_SORASH[tanlov])


@dp.callback_query(F.data.startswith("sinf_"))
async def sinf_tanlandi(callback: CallbackQuery, state: FSMContext):
    sinf_raqam = callback.data.split("_")[1]
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    u[SINF] = SINF_SOZI[t].format(sinf_raqam)
    faylga_saqla()

    await callback.answer()
    await state.set_state(Royxat.telefon)
    await callback.message.answer(TEL_SORASH[t], reply_markup=telefon_klaviaturasi(t))


@dp.callback_query(F.data == "sozlama_til")
async def sozlama_til_cb(callback: CallbackQuery):
    u = foydalanuvchi(callback.from_user.id)
    await callback.answer()
    await callback.message.answer(TIL_TANLASH[u[TIL]], reply_markup=til_klaviaturasi())


@dp.callback_query(F.data == "sozlama_ism")
async def sozlama_ism_cb(callback: CallbackQuery, state: FSMContext):
    u = foydalanuvchi(callback.from_user.id)
    await callback.answer()
    await state.set_state(IsmOzgartirish.ism)
    await callback.message.answer(ISM_SORASH[u[TIL]])


@dp.callback_query(F.data.startswith("kun_"))
async def kun_tanlandi(callback: CallbackQuery):
    kun_idx = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    kun_nomi = KUN_NOMLARI[t][kun_idx]
    darslar = "\n".join(JADVAL[kun_idx])
    matn = f"📅 {kun_nomi}:\n\n{darslar}"

    await callback.answer()
    if callback.message.text != matn:
        await callback.message.edit_text(matn, reply_markup=kun_inline(t))


@dp.callback_query(F.data.in_(("qiyinlik_oson", "qiyinlik_qiyin")))
async def qiyinlik_tanlandi(callback: CallbackQuery):
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    if not royxatdan_otgan(u):
        await callback.answer()
        await callback.message.answer(AVVAL_ROYHAT[t])
    else:
        daraja = callback.data.split("_")[1]
        QIYINLIK_HOLATI[u[ID]] = daraja

        g = oyin_topish(u[ID])
        if g is None:
            g = [u[ID], 0, 0, 0]
            OYINLAR.append(g)
        else:
            g[1] = 0
            g[2] = 0
            g[3] = 0

        await callback.answer()
        savol_matn, klaviatura = savol_yaratish(u[ID], t)
        await callback.message.answer(savol_matn, reply_markup=klaviatura)


@dp.callback_query(F.data.startswith("javob_"))
async def viktorina_javob(callback: CallbackQuery):
    tanlangan = int(callback.data.split("_")[1])
    u = foydalanuvchi(callback.from_user.id)
    t = u[TIL]
    g = oyin_topish(u[ID])

    await callback.answer()
    if g is None:
        return

    if tanlangan == g[3]:
        g[2] = g[2] + 1
        natija_belgi = TOGRI_JAVOB[t]
    else:
        natija_belgi = NOTOGRI_JAVOB[t].format(g[3])

    eski_matn = callback.message.text or ""
    await callback.message.edit_text(f"{eski_matn}\n{natija_belgi}")

    if g[1] < 5:
        savol_matn, klaviatura = savol_yaratish(u[ID], t)
        await callback.message.answer(savol_matn, reply_markup=klaviatura)
    else:
        yakuniy_ball = g[2]
        if yakuniy_ball > u[REKORD]:
            u[REKORD] = yakuniy_ball
            faylga_saqla()
        await callback.message.answer(VIKTORINA_TUGADI[t].format(yakuniy_ball))


# --- FSM HOLAT HANDLERLARI ---

@dp.message(Royxat.ism)
async def royxat_ism(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.text is None:
        await message.answer(XATO_ISM[t])
    else:
        ism = message.text.strip()
        if len(ism) >= 2 and len(ism) <= 30 and ism.replace(" ", "").isalpha():
            u[ISM] = ism
            faylga_saqla()
            await state.set_state(Royxat.sinf)
            await message.answer(SINF_SORASH[t], reply_markup=sinf_klaviaturasi())
        else:
            await message.answer(XATO_ISM[t])


@dp.message(Royxat.sinf)
async def royxat_sinf_matn(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(SINF_SORASH[u[TIL]], reply_markup=sinf_klaviaturasi())


@dp.message(Royxat.telefon, F.contact)
async def royxat_telefon_kontakt(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    kontakt = message.contact
    if kontakt.user_id != message.from_user.id:
        await message.answer(BOSHQA_TEL[t], reply_markup=telefon_klaviaturasi(t))
    else:
        u[TEL] = kontakt.phone_number
        faylga_saqla()
        await state.clear()
        await message.answer(ROYHAT_BITDI[t])
        await message.answer(SALOM_MENYU[t].format(u[ISM]), reply_markup=asosiy_menyu(t))


@dp.message(Royxat.telefon)
async def royxat_telefon_boshqa(message: Message):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    await message.answer(TEL_TUGMA_BOSING[t], reply_markup=telefon_klaviaturasi(t))


@dp.message(IsmOzgartirish.ism)
async def ism_ozgartirish_holat(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.text is None:
        await message.answer(XATO_ISM[t])
    else:
        ism = message.text.strip()
        if len(ism) >= 2 and len(ism) <= 30 and ism.replace(" ", "").isalpha():
            u[ISM] = ism
            faylga_saqla()
            await state.clear()
            await message.answer(ISM_OZGARDI[t].format(ism), reply_markup=asosiy_menyu(t))
        else:
            await message.answer(XATO_ISM[t])


@dp.message(Adminga.xabar)
async def adminga_xabar_holat(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    if message.text is None or message.text.strip() == "":
        await message.answer(ADMIN_YOZISH_SORASH[t])
    else:
        xabar_matni = f"📩 Adminga: {u[ISM]} ({u[SINF]}, id {u[ID]}): {message.text.strip()}"
        try:
            await message.bot.send_message(ADMIN_ID, xabar_matni)
        except Exception:
            pass
        await state.clear()
        await message.answer(ADMIN_YUBORILDI[t], reply_markup=asosiy_menyu(t))


@dp.message(Kalkulyator.misol, F.text)
async def kalkulyator_holat(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    matn = message.text.strip()

    # Menyudagi boshqa tugma bosilsa kalkulyatordan chiqadi
    barcha_menyu_tugmalari = (
        TUGMA_JADVAL
        + TUGMA_VAZIFA
        + TUGMA_VIKTORINA
        + TUGMA_REYTING
        + TUGMA_KALKULYATOR
        + TUGMA_MASLAHAT
        + TUGMA_PROFIL
        + TUGMA_SOZLAMALAR
        + TUGMA_ADMIN
        + TUGMA_YORDAM
    )
    if matn in barcha_menyu_tugmalari:
        await state.clear()
        await menyu_tugmalari(message, state)
        return

    # Masalan: "12 + 7%" yoki "12 + 7"
    foiz_bilan = False
    if matn.endswith("%"):
        foiz_bilan = True
        matn = matn[:-1].strip()

    qismlar = matn.split()
    if len(qismlar) != 3:
        await message.answer(KALKULYATOR_FORMAT[t])
    else:
        try:
            son1 = float(qismlar[0])
            amal = qismlar[1]
            if foiz_bilan:
                son2 = son1 * float(qismlar[2]) / 100
            else:
                son2 = float(qismlar[2])

            if amal == "+":
                natija = son1 + son2
            else:
                if amal == "-":
                    natija = son1 - son2
                else:
                    if amal == "*":
                        natija = son1 * son2
                    else:
                        if amal == "/":
                            if son2 == 0:
                                await message.answer(NOLGA_BOLISH[t])
                                return
                            natija = son1 / son2
                        else:
                            await message.answer(KALKULYATOR_FORMAT[t])
                            return

            if natija == int(natija):
                natija_chiqishi = int(natija)
            else:
                natija_chiqishi = round(natija, 4)

            if foiz_bilan:
                ifol = f"{message.text.strip()} = {natija_chiqishi}"
            else:
                ifol = f"{matn} = {natija_chiqishi}"

            await message.answer(f"🧮 {ifol}")
        except ValueError:
            await message.answer(KALKULYATOR_FORMAT[t])


# --- ASOSIY MENYU TUGMALARI ---

@dp.message(F.text)
async def menyu_tugmalari(message: Message, state: FSMContext):
    u = foydalanuvchi(message.from_user.id)
    t = u[TIL]
    text = message.text

    if text in TUGMA_JADVAL:
        await message.answer(JADVAL_TANLASH[t], reply_markup=kun_inline(t))
    else:
        if text in TUGMA_VAZIFA:
            if len(VAZIFALAR) == 0:
                await message.answer(VAZIFA_YOQ[t])
            else:
                satrlar = []
                for idx, v in enumerate(VAZIFALAR, start=1):
                    satrlar.append(f"{idx}. {v}")
                await message.answer(VAZIFA_SARLAVHA[t].format("\n".join(satrlar)))
        else:
            if text in TUGMA_VIKTORINA:
                if not royxatdan_otgan(u):
                    await message.answer(AVVAL_ROYHAT[t])
                else:
                    await message.answer(VIKTORINA_QIYINLIK[t], reply_markup=qiyinlik_inline(t))
            else:
                if text in TUGMA_REYTING:
                    # sort() ishlatmasdan, sikl bilan eng kattalarini topish
                    nomzodlar = []
                    for f in FOYDALANUVCHILAR:
                        if royxatdan_otgan(f) and f[REKORD] > 0:
                            nomzodlar.append(f)

                    if len(nomzodlar) == 0:
                        await message.answer(REYTING_BOSH[t])
                    else:
                        top5 = []
                        ishlatilgan = []
                        while len(top5) < 5 and len(ishlatilgan) < len(nomzodlar):
                            eng_kattasi = None
                            for f in nomzodlar:
                                if f[ID] not in ishlatilgan:
                                    if eng_kattasi is None or f[REKORD] > eng_kattasi[REKORD]:
                                        eng_kattasi = f
                            if eng_kattasi is None:
                                break
                            top5.append(eng_kattasi)
                            ishlatilgan.append(eng_kattasi[ID])

                        satrlar = []
                        for i, oq in enumerate(top5, start=1):
                            satrlar.append(f"{i}. {oq[ISM]} ({oq[SINF]}) - {oq[REKORD]}")
                        await message.answer(REYTING_BOSHI[t] + "\n".join(satrlar))
                else:
                    if text in TUGMA_KALKULYATOR:
                        await state.set_state(Kalkulyator.misol)
                        await message.answer(KALKULYATOR_BOSHLASH[t])
                    else:
                        if text in TUGMA_MASLAHAT:
                            maslahat_3til = random.choice(MASLAHATLAR)
                            await message.answer(maslahat_3til[t])
                        else:
                            if text in TUGMA_PROFIL:
                                if not royxatdan_otgan(u):
                                    await message.answer(AVVAL_ROYHAT[t])
                                else:
                                    matn = PROFIL_MATNI[t].format(
                                        u[ISM], u[SINF], u[TEL], u[REKORD], TIL_NOMLARI[t]
                                    )
                                    await message.answer(matn, reply_markup=sozlama_inline(t))
                            else:
                                if text in TUGMA_SOZLAMALAR:
                                    await message.answer(
                                        SOZLAMALAR_MATNI[t], reply_markup=sozlama_inline(t)
                                    )
                                else:
                                    if text in TUGMA_ADMIN:
                                        if not royxatdan_otgan(u):
                                            await message.answer(AVVAL_ROYHAT[t])
                                        else:
                                            await state.set_state(Adminga.xabar)
                                            await message.answer(ADMIN_YOZISH_SORASH[t])
                                    else:
                                        await message.answer(TUSHUNMADIM[t])


@dp.message()
async def boshqa_xabarlar(message: Message):
    u = foydalanuvchi(message.from_user.id)
    await message.answer(TUSHUNMADIM[u[TIL]])


async def main():
    fayldan_oqish()
    bot = Bot(token=TOKEN)
    await bot.set_my_commands(
        [
            BotCommand(command="start", description="Boshlash"),
            BotCommand(command="til", description="Tilni o'zgartirish"),
            BotCommand(command="profil", description="Profil"),
            BotCommand(command="bekor", description="Bekor qilish"),
            BotCommand(command="help", description="Yordam"),
        ]
    )
    print("Bot ishga tushdi...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())