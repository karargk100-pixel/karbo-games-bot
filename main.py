
import asyncio
import os
import random
import karbo

TOKEN = os.getenv("KARBO_BOT_TOKEN")

active_games = {}
scores = {}

QUESTIONS = [
    {
        "q": "ما عاصمة العراق؟",
        "a": "بغداد"
    },
    {
        "q": "كم عدد أيام الأسبوع؟",
        "a": "7"
    },
    {
        "q": "ما أكبر كوكب في المجموعة الشمسية؟",
        "a": "المشتري"
    },
    {
        "q": "كم يساوي 5 × 5؟",
        "a": "25"
    }
]


async def main():
    if not TOKEN:
        raise RuntimeError("KARBO_BOT_TOKEN is missing")

    async with karbo.KarboBot(TOKEN) as bot:
        ws = karbo.KarboBotWS(TOKEN)
        me = await bot.get_me()

        print(f"Bot connected: {me.name}")

        @ws.on_message
        async def on_message(msg: karbo.Message):
            if msg.user_id == me.bot_id or msg.type != 0:
                return

            chat_id = msg.chat_id
            user_id = msg.user_id
            text = (msg.content or "").strip()

            if text in ["/games", "!العاب", "العاب"]:
                await bot.send_message(
                    chat_id,
                    "🎮 أهلاً بك في K GAMES!\n\n"
                    "🎯 !خمن - لعبة تخمين الرقم\n"
                    "🧠 !سؤال - سؤال ثقافي\n"
                    "🏆 !نقاط - رصيدك من النقاط"
                )

            elif text == "!خمن":
                number = random.randint(1, 10)
                active_games[chat_id] = {
                    "number": number,
                    "winner": False
                }

                await bot.send_message(
                    chat_id,
                    "🎯 بدأت لعبة تخمين الرقم!\n"
                    "اختر رقماً من 1 إلى 10.\n"
                    "أول عضو يخمن الرقم الصحيح يفوز بنقطة!"
                )

            elif chat_id in active_games and text.isdigit():
                game = active_games[chat_id]
                guess = int(text)

                if not 1 <= guess <= 10:
                    return

                if guess == game["number"]:
                    scores[user_id] = scores.get(user_id, 0) + 1
                    del active_games[chat_id]

                    await bot.send_message(
                        chat_id,
                        f"🎉 مبروك! لقد فزت يا صاحب المعرف {user_id}\n"
                        f"🏆 مجموع نقاطك: {scores[user_id]}"
                    )

                else:
                    await bot.send_message(
                        chat_id,
                        "❌ مو هذا الرقم! حاول مرة ثانية."
                    )

            elif text == "!سؤال":
                question = random.choice(QUESTIONS)
                active_games[chat_id] = {
                    "answer": question["a"],
                    "winner": False,
                    "type": "quiz"
                }

                await bot.send_message(
                    chat_id,
                    f"🧠 سؤال للجميع:\n{question['q']}\n"
                    "أول واحد يجاوب صح يفوز!"
                )

            elif (
                chat_id in active_games
                and active_games[chat_id].get("type") == "quiz"
            ):
                game = active_games[chat_id]

                if text.casefold() == game["answer"].casefold():
                    scores[user_id] = scores.get(user_id, 0) + 1
                    del active_games[chat_id]

                    await bot.send_message(
                        chat_id,
                        f"🏆 إجابة صحيحة!\n"
                        f"مبروك يا صاحب المعرف {user_id}\n"
                        f"نقاطك: {scores[user_id]}"
                    )

            elif text == "!نقاط":
                await bot.send_message(
                    chat_id,
                    f"🏆 نقاطك الحالية: {scores.get(user_id, 0)}"
                )

        await ws.run_forever()


if __name__ == "__main__":
    asyncio.run(main())
