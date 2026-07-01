import asyncio
import os
import random
from datetime import datetime
from telethon import TelegramClient
from telethon.tl.functions.stories import SendStoryRequest
from telethon.tl.types import InputMediaUploadedPhoto
from telethon.errors import FloodWaitError

art = """•••••   •••••  •••••  •••••   •••••   •••••   •••••
•         •    •      •       •   •   •   •     •
••••      •    •••    ••••    •••••   •   •     •
•         •      •        •   •   •   •   •     •
•••••     •   •••••  •••••    •   •   •••••     •

by @GoatsReviews
"""



print = (art) 

q = input("Напиши свой Api_id: ")
q1 = input("Напиши свой Api_hash: ")


API_ID = q  #Замени на свой Api_id
API_HASH = q1  #Замени на свой Api_Hash 
API_HASH = "" #Замени на свой Api_Hash
MEDIA_FOLDER = "stories"
CHAT_NAME = "" #Замени на другой канал
USERS_PER_STORY = 5
STORY_INTERVAL_MINUTES = 180  
CHANNEL_LINK = "" #Замени на другую ссылку своего канала

client = TelegramClient("session", API_ID, API_HASH)

async def get_chat_users(chat_name):
    try:
        chat = await client.get_entity(chat_name)
        participants = await client.get_participants(chat)
        users = [user for user in participants if user.username and not user.bot]
        print(f"✅ В чате {len(users)} пользователей с username")
        return users, chat
    except Exception as e:
        print(f"❌ Ошибка получения чата: {e}")
        return None, None

async def get_random_photo():
    if not os.path.exists(MEDIA_FOLDER):
        os.makedirs(MEDIA_FOLDER)
        print(f"📁 Создана папка {MEDIA_FOLDER}/")
        return None
    
    files = [f for f in os.listdir(MEDIA_FOLDER) 
             if f.lower().endswith((".jpg", ".png", ".jpeg", ".webp"))]
    
    if not files:
        print(f"❌ Нет фото в папке {MEDIA_FOLDER}/")
        return None
    
    photo = random.choice(files)
    return os.path.join(MEDIA_FOLDER, photo)

async def get_mentions(users, count):
    if not users:
        return [], []
    
    mention_count = min(count, len(users))
    selected = random.sample(users, mention_count)
    mentions = [f"@{user.username}" for user in selected]
    return mentions, selected

async def publish_story():
    photo_path = await get_random_photo()
    if not photo_path:
        print("⏭️ Нет фото для публикации")
        return
    
    users, chat = await get_chat_users(CHAT_NAME)
    if not users:
        print("⏭️ Нет пользователей для тегов")
        return
    
    mentions, selected_users = await get_mentions(users, USERS_PER_STORY)
    
    mention_text = " ".join(mentions) if mentions else "🔥"
    caption = f"{mention_text}\n\n🔥 Подписывайся: {CHANNEL_LINK}"
    
    try:
        file = await client.upload_file(photo_path)
        
               
        try:
            result = await client(SendStoryRequest(
                peer='me',
                media=InputMediaUploadedPhoto(file=file),
                caption=caption,
                pinned=False,
                period=86400
            ))
        except TypeError as e:
            # Если ошибка про privacy_rules - пробуем с пустым списком
            if "privacy_rules" in str(e):
                print("🔄 Пробую с privacy_rules=[]...")
                result = await client(SendStoryRequest(
                    peer='me',
                    media=InputMediaUploadedPhoto(file=file),
                    caption=caption,
                    privacy_rules=[],
                    pinned=False,
                    period=86400
                ))
            else:
                raise e
        
        usernames = ", ".join([f"@{u.username}" for u in selected_users])
        print(f"✅ История опубликована!")
        print(f"📸 Фото: {os.path.basename(photo_path)}")
        print(f"📌 Теги: {usernames}")
        print(f"🔗 Ссылка: {CHANNEL_LINK}")
        print(f"🆔 ID истории: {result.id}")
        
        with open("story_log.txt", "a", encoding="utf-8") as log:
            log.write(f"{datetime.now()} | {os.path.basename(photo_path)} | {usernames}\n")
        
    except FloodWaitError as e:
        print(f"⏳ Флуд: жди {e.seconds} сек")
        await asyncio.sleep(e.seconds)
        await publish_story()
        
    except Exception as e:
        print(f"❌ Ошибка публикации: {e}")

async def main():
    print("🚀 Запуск бота для историй...")
    
    await client.start()
    print("✅ Авторизация успешна!")
    print(f"📁 Папка: {MEDIA_FOLDER}/")
    print(f"📢 Чат: {CHAT_NAME}")
    print(f"👥 Тегать: {USERS_PER_STORY} чел")
    print(f"⏱️ Интервал: {STORY_INTERVAL_MINUTES} мин")
    print(f"🔗 Ссылка: {CHANNEL_LINK}")
    
    await publish_story()
    
    while True:
        wait_seconds = STORY_INTERVAL_MINUTES * 60
        print(f"\n⏳ Следующая через {STORY_INTERVAL_MINUTES} минут...")
        await asyncio.sleep(wait_seconds)
        await publish_story()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Остановлен")