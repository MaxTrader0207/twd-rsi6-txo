"""推播：Telegram 與／或 LINE（Messaging API）。有設定哪個就發哪個，都沒設定就只印出來。

環境變數（放在 GitHub repo 的 Secrets）：
  TG_TOKEN、TG_CHAT_ID     Telegram bot token 與聊天室 id
  LINE_TOKEN、LINE_TO      LINE Messaging API 的 channel access token 與接收者 userId／groupId

手動測試：python backend/notify.py "測試訊息"
"""
import os
import sys

import requests

SITE = os.environ.get("SITE_URL", "https://maxtrader0207.github.io/twd-rsi6-txo/")
TITLE = "【台幣RSI×TXO v1.0】"


def _telegram(text):
    tok, chat = os.environ.get("TG_TOKEN"), os.environ.get("TG_CHAT_ID")
    if not (tok and chat):
        return None
    r = requests.post(f"https://api.telegram.org/bot{tok}/sendMessage",
                      json={"chat_id": chat, "text": text, "disable_web_page_preview": True}, timeout=30)
    return r.status_code


def _line(text):
    tok, to = os.environ.get("LINE_TOKEN"), os.environ.get("LINE_TO")
    if not (tok and to):
        return None
    r = requests.post("https://api.line.me/v2/bot/message/push",
                      headers={"Authorization": f"Bearer {tok}"},
                      json={"to": to, "messages": [{"type": "text", "text": text[:4900]}]}, timeout=30)
    return r.status_code


def send(body):
    """回傳成功送出的管道清單。推播失敗不會讓主流程中斷。"""
    text = f"{TITLE}\n{body}\n{SITE}"
    print("---- notify ----\n" + text, flush=True)
    sent = []
    for name, fn in (("telegram", _telegram), ("line", _line)):
        try:
            code = fn(text)
            if code is None:
                continue
            if code == 200:
                sent.append(name)
            else:
                print(f"notify {name} 失敗：HTTP {code}", flush=True)
        except Exception as e:  # 不印出例外內容以外的機密
            print(f"notify {name} 例外：{type(e).__name__}", flush=True)
    if not sent:
        print("notify：未設定推播管道或全部失敗", flush=True)
    return sent


if __name__ == "__main__":
    send(" ".join(sys.argv[1:]) or "測試訊息")
