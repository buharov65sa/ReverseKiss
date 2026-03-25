import asyncio
import time
from collections import defaultdict

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.enums import ChatType


BOT_TOKEN = "8226784354:AAGA6TvSkqeZlPKC5kMsjagrqASAq8bpm8E"
OWNER_ID = 8561483754
FLOOD_LIMIT = 4   

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# (chat_id, user_id) 
flood_dict = defaultdict(list)


@dp.message(lambda message: message.chat.type in [ChatType.GROUP, ChatType.SUPERGROUP])
async def anti_flood(message: types.Message):
    if not message.from_user or message.from_user.is_bot:
        return

    user_id = message.from_user.id
    chat_id = message.chat.id
    now = time.time()

    key = (chat_id, user_id)

    flood_dict[key].append(now)
    flood_dict[key] = [t for t in flood_dict[key] if now - t < 1.0]

    if len(flood_dict[key]) >= FLOOD_LIMIT:
        try:
            
            await bot.ban_chat_member(chat_id, user_id, revoke_messages=True)

            
            username = message.from_user.username or message.from_user.first_name
            await bot.send_message(
                chat_id,
                f"получил пизды {username}",
                disable_notification=True   
            )

            print(f"[REVERSE KISS] ВЫЕБАН: {user_id} ({username})")
            del flood_dict[key]

        except Exception as e:
            print(f"Ошибка бана {user_id}: {e}")


@dp.message(Command("unban"))
async def unban_user(message: types.Message):
    if message.from_user.id != OWNER_ID:
        return

    args = message.text.split()
    if len(args) < 2:
        return  

    try:
        user_id = int(args[1])
        await bot.unban_chat_member(message.chat.id, user_id)

       
        await bot.send_message(
            message.chat.id,
            f"дали ему отсосать @{user_id}",
            disable_notification=True
        )

        print(f"[REVERSE KISS] РАЗБАНЕН: {user_id}")

    except Exception:
        pass  # тихо


@dp.message(Command("ban"))
async def ban_user(message: types.Message):
    if message.from_user.id != OWNER_ID:
        return

    args = message.text.split()
    if len(args) < 2:
        return

    try:
        user_id = int(args[1])
        await bot.ban_chat_member(message.chat.id, user_id, revoke_messages=True)

        await bot.send_message(
            message.chat.id,
            f"получил пизды @{user_id}",
            disable_notification=True
        )

    except Exception:
        pass


async def main():
    print(" BOT ЗАПУЩЕН")
    print(f"Лимит: {FLOOD_LIMIT}/сек → получил пизды")
    print(f"OWNER: {OWNER_ID} (только ты можешь /unban и /ban)")

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
