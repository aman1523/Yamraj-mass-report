import asyncio
import random
import os
from telethon import TelegramClient
from telethon.tl.functions.messages import ReportRequest
from telethon.tl.types import (
    InputReportReasonSpam,
    InputReportReasonViolence,
    InputReportReasonPornography,
    InputReportReasonOther
)
from flask import Flask, request, jsonify
from threading import Thread

app = Flask(name)

# ─── TELEGRAM API CREDENTIALS ──────────────────────────────
API_ID = 123456          # 🔑 CHANGE KARO (my.telegram.org)
API_HASH = 'your_hash'   # 🔑 CHANGE KARO

@app.route('/')
def home():
    return "🚀 Mass Report Bot is Running!"

@app.route('/start', methods=['POST'])
def start_report():
    data = request.json
    target = data.get('target')
    count = int(data.get('count', 5))
    accounts = data.get('accounts', [])

    if not target or not accounts:
        return jsonify({'status': 'error', 'message': 'Target and accounts required'})

    Thread(target=run_reports, args=(target, accounts, count)).start()
    return jsonify({'status': 'started', 'message': f'Reporting {target} with {len(accounts)} accounts'})

def run_reports(target, accounts, count):
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    loop.run_until_complete(mass_report(target, accounts, count))

async def mass_report(target, accounts, count):
    total = 0
    for phone in accounts:
        try:
            session_file = f'session_{phone}.session'
            client = TelegramClient(session_file, API_ID, API_HASH)
            await client.start(phone=phone)
            entity = await client.get_entity(target)

            for i in range(count):
                reason = random.choice([
                    InputReportReasonSpam(),
                    InputReportReasonViolence(),
                    InputReportReasonPornography(),
                    InputReportReasonOther()
                ])

                await client(ReportRequest(
                    peer=entity,
                    id=[random.randint(1, 1000000)],
                    reason=reason,
                    message='Spam and harmful content'
                ))

                total += 1
                await asyncio.sleep(random.randint(3, 7))

            await client.disconnect()

        except Exception as e:
            print(f"❌ Error with {phone}: {e}")

    print(f"✅ Total reports sent: {total}")

if name == "main":
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
