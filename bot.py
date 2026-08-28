import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")

GIFT_API = "https://giftasset.gifts/api/v1/gifts/get_gifts_price_list"
TON_API = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("💎 سعر TON", callback_data="ton"),
            InlineKeyboardButton("🎁 الهدايا", callback_data="gifts")
        ]
    ]

    await update.message.reply_text(
        "🎁 أهلاً بك في TON HUB\n\n"
        "💎 أسعار TON والهدايا بشكل مباشر\n"
        "اختر من القائمة:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def ton_price():
    try:
        response = requests.get(TON_API, timeout=10)
        data = response.json()
        return data["the-open-network"]["usd"]
    except Exception:
        return None


async def gift_prices():
    try:
        response = requests.get(
            GIFT_API,
            params={"models": "false"},
            timeout=15
        )
        response.raise_for_status()
        return response.json()
    except Exception:
        return None


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "ton":
        price = await ton_price()

        if price is None:
            text = "❌ تعذر جلب سعر TON حالياً."
        else:
            text = (
                "💎 سعر TON الحالي\n\n"
                f"💰 1 TON = ${price:.4f}\n\n"
                "🔄 السعر يتحدث من السوق."
            )

        await query.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 رجوع", callback_data="home")]
            ])
        )

    elif query.data == "gifts":
        data = await gift_prices()

        if not data or "collection_floors" not in data:
            await query.edit_message_text(
                "❌ تعذر جلب أسعار الهدايا حالياً.",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("🔙 رجوع", callback_data="home")]
                ])
            )
            return

        floors = data["collection_floors"]

        # ترتيب حسب أقل Floor متوفر
        items = []

        for name, markets in floors.items():
            prices = []

            for market in ["tonnel", "getgems", "portals", "mrkt"]:
                value = markets.get(market)

                if isinstance(value, (int, float)):
                    prices.append(value)

            if prices:
                items.append((min(prices), name, markets))

        items.sort(key=lambda x: x[0])

        text = "🎁 أسعار الهدايا الحالية\n\n"

        for floor, name, markets in items[:15]:
            text += f"🎁 {name}\n"
            text += f"💰 Floor: {floor} TON\n"

            if markets.get("tonnel"):
                text += f"• Tonnel: {markets['tonnel']} TON\n"

            if markets.get("getgems"):
                text += f"• GetGems: {markets['getgems']} TON\n"

            if markets.get("portals"):
                text += f"• Portals: {markets['portals']} TON\n"

            text += "\n"

        text += "🔄 البيانات من مصادر السوق."

        await query.edit_message_text(
            text[:4096],
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 تحديث", callback_data="gifts")],
                [InlineKeyboardButton("🔙 رجوع", callback_data="home")]
            ])
        )

    elif query.data == "home":
        keyboard = [
            [
                InlineKeyboardButton("💎 سعر TON", callback_data="ton"),
                InlineKeyboardButton("🎁 الهدايا", callback_data="gifts")
            ]
        ]

        await query.edit_message_text(
            "🎁 TON HUB\n\nاختر الخدمة:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN غير موجود")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(buttons))

    print("TON HUB BOT is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
