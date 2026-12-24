# Python TCP Chat | دردشة جماعية

Run a group chat in your terminal with Python 3.10+ on Windows, Linux or macOS. No external packages required.

## Quick start

Open a terminal in the project folder and start the server.

```sh
python FinishedServer.py
```

Open a separate terminal for each participant.

```sh
python FinishedClient.py
```

Use `python3` or `py` if your system uses that command. Enter a display name and a unique ID (1–32 printable characters each). Choose 1 to list users, 2 to chat, or 3 to exit. Everyone connected receives group messages. Type `end` to return to the menu. Press Ctrl+C to stop the server.

## Local network

The default address is 127.0.0.1. To connect across a trusted LAN, replace 192.168.1.10 with the server's local IPv4 address in both commands.

```sh
python FinishedServer.py --host 192.168.1.10 --port 12355
python FinishedClient.py --host 192.168.1.10 --port 12355
```

Allow the chosen TCP port on the private network if needed. Messages are plaintext and IDs are temporary labels. Keep the server off the public internet. Both programs must use this version, which separates UTF-8 messages with newlines. Each line allows 4095 bytes before the newline.

## التشغيل بالعربي

ثبّت Python 3.10 أو أحدث وافتح الطرفية داخل مجلد المشروع. شغّل السيرفر بالأمر الأول في قسم Quick start، ثم افتح طرفية جديدة لكل مستخدم وشغّل الأمر الثاني. أدخل اسمك ومعرّفًا مختلفًا لكل مستخدم.

اختر 1 لعرض المتصلين، أو 2 للدردشة مع الجميع. اكتب `end` للرجوع للقائمة ثم 3 للخروج. لإيقاف السيرفر اضغط Ctrl+C.

للدردشة بين أجهزة مختلفة استخدم أوامر Local network بعد استبدال العنوان بعنوان جهاز السيرفر. استخدم شبكة محلية موثوقة لأن الرسائل غير مشفّرة.

## Tests

```sh
python -m unittest -v
```
