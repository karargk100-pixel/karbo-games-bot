
import os
import asyncio
import random
import karbo

TOKEN = os.environ["KARBO_BOT_TOKEN"]

games = {}
scores = {}

QUESTIONS = [
    ("كم عدد أيام الأسبوع؟", "7"),
    ("كم يساوي 5 + 5؟", "10"),
    ("ما لون السماء غالباً؟", "ازرق"),
]

async def main():
    async with karbo.KarboBot(TOKEN) as bot:
        ws = karbo.KarboBotWS(TOKEN)
        me = await bot.get_me()

        @ws.on_message
        async def on_message(msg: karbo.Message):
            if msg.user_id == me.bot_id:
                return

            if msg.type != 0 or msg.chat_type != 0:
                return

            chat = msg.chat_id
            user = msg.user_id
            text = (msg.content or "").strip()

            if text == "!العاب":
                await bot.send_message(
                    chat,
                    "🎮 ألعاب K GAMES\n"
                    "!خمن - لعبة تخمين رقم\n"
                    "!سؤال - سؤال وجواب\n"
                    "!نقاط - نقاطك\n"
                    "!المتصدرين - أعلى النقاط\n"
                    "!ايقاف - إيقاف اللعبة"
                )

            elif text == "!خمن":
                number = random.randint(1, 10)
                games[chat] = {
                    "type": "guess",
                    "number": number
                }
                await bot.send_message(
                    chat,
                    "🎯 خمن الرقم من 1 إلى 10!"
                )

            elif text == "!سؤال":
                question, answer = random.choice(QUESTIONS)
                games[chat] = {
                    "type": "quiz",
                    "answer": answer
                }
                await bot.send_message(
                    chat,
                    "🧠 سؤال: " + question
                )

            elif text == "!ايقاف":
                games.pop(chat, None)
                await bot.send_message(chat, "تم إيقاف اللعبة.")

            elif text == "!نقاط":
                points = scores.get(chat, {}).get(user, 0)
                await bot.send_message(
                    chat,
                    f"⭐ نقاطك: {points}"
                )

            elif text == "!المتصدرين":
                board = scores.get(chat, {})
                if not board:
                    await bot.send_message(chat, "لا توجد نقاط بعد.")
                else:
                    top = sorted(
                        board.items(),
                        key=lambda item: item[1],
                        reverse=True
                    )[:5]

                    result = "🏆 المتصدرون:\n"
                    for i, (uid, points) in enumerate(top, 1):
                        result += f"{i}. {uid}: {points} نقطة\n"

                    await bot.send_message(chat, result)

            elif chat in games:
                game = games[chat]
                correct = False

                if game["type"] == "guess":
                    if text.isdigit():
                        guess = int(text)
                        if guess == game["number"]:
                            correct = True
                        elif 1 <= guess <= 10:
                            await bot.send_message(
                                chat,
                                "❌ مو هذا الرقم، حاول مرة ثانية!"
                            )

                elif game["type"] == "quiz":
                    answer = game["answer"]
                    if text.lower() == answer.lower():
                        correct = True

                if correct:
                    scores.setdefault(chat, {})
                    scores[chat][user] = (
                        scores[chat].get(user, 0) + 1
                    )
                    games.pop(chat, None)
                    await bot.send_message(
                        chat,
                        f"🎉 أحسنت! ربحت نقطة. مجموع نقاطك: "
                        f"{scores[chat][user]}"
                    )

        print("K GAMES is running!")
        await ws.run_forever()

if __name__ == "__main__":
    asyncio.run(main())
