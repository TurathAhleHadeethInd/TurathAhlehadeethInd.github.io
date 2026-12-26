import os,json,urllib.request,pathlib
TOKEN=os.environ["BOT_TOKEN"]
def api(method,**kw):
    req=urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/{method}",data=json.dumps(kw).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(req))
books_path=pathlib.Path("books.json"); state_path=pathlib.Path("bot_state.json")
books=json.loads(books_path.read_text()) if books_path.exists() else []
state=json.loads(state_path.read_text()) if state_path.exists() else {"offset":0}
res=api("getUpdates",offset=state["offset"],timeout=0,allowed_updates=["channel_post","edited_channel_post"])
for u in res.get("result",[]):
    state["offset"]=u["update_id"]+1
    post=u.get("channel_post") or u.get("edited_channel_post") or {}
    cap=(post.get("caption") or "").strip()
    if not cap or not post.get("document"): continue
    import re as _re
    parts=[p.strip() for p in _re.split(r"[|\-–—:,،/]",cap) if p.strip()]
    title=parts[0]; author=parts[1] if len(parts)>1 else "—"; topic=parts[2] if len(parts)>2 else "دیگر"
    chat=post["chat"]; username=chat.get("username"); mid=post["message_id"]
    link=f"https://t.me/{username}/{mid}" if username else ""
    existing=[b for b in books if b.get("link")==link]
    if existing and existing[0].get("download"): pass
    elif True:
        entry={"title":title,"author":author,"topic":topic,"link":link}
        try:
            fid=post["document"]["file_id"]; info=api("getFile",file_id=fid)
            fp=info["result"]["file_path"]; data=urllib.request.urlopen(f"https://api.telegram.org/file/bot{TOKEN}/{fp}").read()
            pathlib.Path("pdfs").mkdir(exist_ok=True); fn=f"pdfs/{mid}.pdf"; pathlib.Path(fn).write_bytes(data); entry["download"]=fn
        except Exception as e: print("download fail",e)
        (existing[0].update(entry) if existing else books.append(entry))
books_path.write_text(json.dumps(books,ensure_ascii=False,indent=1))
state_path.write_text(json.dumps(state))
print(len(books))
