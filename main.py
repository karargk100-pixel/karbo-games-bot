
import asyncio
import os
import random
import karbo

TOKEN = os.getenv("KARBO_BOT_TOKEN")

games = {}
scores = {}

QUESTIONS = [
    ("ما عاصمة العراق؟", "بغداد"),
    ("كم عدد أيام الأسبوع؟", "7"),
    ("ما أكبر كوكب؟", "المشتري"),
    ("كم حاصل 5 × 5؟", "25"),
    ("ما لون السماء الصافية؟", "أزرق"),
    ("كم عدد أشهر السنة؟", "12"),
]

def add_point(chat_id, user_id):
    scores.setdefault(chat_id, {})
    scores[chat_id][user_id] = (
        scores[chat_id].get(user_id, 0) + 1
    )

async def main():
    if not TOKEN:
        raise RuntimeError("KARBO_BOT_TOKEN is missing")

    async with karbo.KarboBot(TOKEN) as bot:
        ws = karbo.KarboBotWS(TOKEN)
        me = await bot.get_me()

        print(f"K GAMES connected: {me.name}")

        @ws.on_message
        async def on_message(msg: karbo.Message):

            if msg.user_id == me.bot_id:
                return

            if msg.type != 0:
                return

            # Public chats only
            if getattr(msg, "chat_type", None) != 0:
                return

            chat_id = msg.chat_id
            user_id = msg.user_id
            text = (msg.content or "").strip()

            if text in ["!العاب", "!ألعاب", "!games"]:
                await bot.send_message(
                    chat_id,
                    "🎮 K GAMES\n\n"
                    "🎯 !خمن - خمن الرقم\n"
                    "🧠 !سؤال - أسئلة ثقافية\n"
                    "🏆 !نقاط - نقاطك\n"
                    "👑 !المتصدرين - ترتيب الفائزين\n"
                    "🛑 !ايقاف - إيقاف اللعبة"
                )
                return

            if text == "!خمن":
                games[chat_id] = {
                    "type": "guess",
                    "number": random.randint(1, 10)
                }

                await bot.send_message(
                    chat_id,
                    "🎯 لعبة تخمين الرقم بدأت!\n"
                    "خمن رقماً من 1 إلى 10.\n"
                    "أول واحد يعرف الرقم يفوز بنقطة!"
                )
                return

            if text == "!سؤال":
                question, answer = random.choice(QUESTIONS)

                games[chat_id] = {
                    "type": "quiz",
                    "answer": answer
                }

                await bot.send_message(
                    chat_id,
                    f"🧠 سؤال للجميع:\n{question}\n"
                    "أول إجابة صحيحة تفوز بنقطة!"
                )
                return

            if text == "!ايقاف":
                if chat_id in games:
                    del games[chat_id]
                    await bot.send_message(
                        chat_id,
                        "🛑 تم إيقاف اللعبة."
                    )
                else:
                    await bot.send_message(
                        chat_id,
                        "ماكو لعبة شغالة حالياً."
                    )
                return

            if text == "!نقاط":
                points = scores.get(chat_id, {}).get(user_id, 0)

                await bot.send_message(
                    chat_id,
                    f"🏆 نقاطك: {points}"
                )
                return

            if text == "!المتصدرين":
                ranking = scores.get(chat_id, {})

                if not ranking:
                    await bot.send_message(
                        chat_id,
                        "لسه ماكو فائزين! ابدأوا اللعب 🎮"
                    )
                    return

                top = sorted(
                    ranking.items(),
                    key=lambda item: item[1],
                    reverse=True
                )[:10]

                result = "👑 أفضل 10 لاعبين:\n\n"

                for index, (player, points) in enumerate(top, 1):
                    result += (
                        f"{index}. {player} — {points} نقطة\n"
                    )

                await bot.send_message(chat_id, result)
                return

            game = games.get(chat_id)

            if not game:
                return

            if game["type"] == "guess" and text.isdigit():
                guess = int(text)

                if not 1 <= guess <= 10:
                    return

                if guess == game["number"]:
                    add_point(chat_id, user_id)
                    del games[chat_id]

                    await bot.send_message(
                        chat_id,
                        f"🎉 مبروك! فزت يا {user_id}\n"
                        f"🏆 نقاطك: "
                        f"{scores[chat_id][user_id]}"
                    )

            elif game["type"] == "quiz":
                if text.casefold() == game["answer"].casefold():
                    add_point(chat_id, user_id)
                    del games[chat_id]

                    await bot.send_message(
                        chat_id,
                        f"🏆 إجابة صحيحة!\n"
                        f"مبروك يا {user_id}\n"
                        f"نقاطك: {scores[chat_id][user_id]}"
                    )

        await ws.run_forever()


if __name__ == "__main__":
    asyncio.run(main())
