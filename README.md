# Выгрузка подписчиков Telegram-канала в CSV

Скрипт сохраняет участников канала или группы Telegram в таблицу CSV: `user_id`, `username`, `имя`, `фамилия`.

Работает через Telethon (MTProto), поэтому видит ровно то, что разрешено вашему аккаунту в Telegram. Ботом это сделать нельзя: Bot API список подписчиков не отдаёт вообще.

## Что понадобится

- Python 3.10 или новее
- Свой `API_ID` и `API_HASH` — бесплатно на [my.telegram.org](https://my.telegram.org) → API development tools
- Аккаунт Telegram, у которого есть доступ к списку участников (админ канала, либо открытая группа)

## Установка

```bash
git clone <URL репозитория>
cd telegram-channel-export

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Скопируйте `.env.example` в `.env` и впишите свои данные:

```bash
cp .env.example .env
```

```dotenv
API_ID=1234567
API_HASH=0123456789abcdef0123456789abcdef
PHONE=+79001234567
```

## Запуск

```bash
python export_channel_subscribers.py 6060748472
```

ID канала можно взять из ссылки `t.me/c/6060748472/…` или из настроек канала. Подходит и полный вид `-1006060748472`:

```bash
python export_channel_subscribers.py -1006060748472 subscribers.csv
```

При первом запуске Telegram пришлёт код входа (в приложение или SMS) и, если включён, спросит пароль 2FA. После этого создаётся `session.session` — следующий запуск входить не просит.

## Что получится

Файл `subscribers_<id>.csv`:

```
user_id,username,first_name,last_name
1056471231,denisb22,Denis,
1086976922,sofwwaa,Софья,Созинова
```

Скрипт пишет, сколько строк выгружено и сколько участников в канале всего — если числа совпали, выгрузка полная.

## Ограничения Telegram

- **Канал (broadcast), которому админ не разрешил смотреть участников:** список не отдаётся никому, ошибка `CHANNEL_PARTICIPANTS_NOT_AVAILABLE`. Это ограничение Telegram, а не скрипта.
- **Телефоны недоступны** — API отдаёт только публичный профиль: id, username, имя, фамилию.
- **Порядок и лимит:** Telegram может отдавать участников порциями; скрипт листает до конца, но на очень больших чатах это занимает время и иногда упирается в лимиты запросов — просто запустите позже.
- Выгружайте данные только с согласия людей и не публикуйте результат: это персональные данные.

## Безопасность

`.env`, `session.session` и `*.csv` уже в `.gitignore` — не добавляйте их в git. Сессия = полный доступ к аккаунту Telegram, файл `.session` никому не передавайте.

## Файлы

| Файл | Назначение |
| --- | --- |
| `export_channel_subscribers.py` | сам скрипт |
| `.env.example` | шаблон настроек |
| `requirements.txt` | зависимости (`telethon`, `python-dotenv`) |
