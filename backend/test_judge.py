import asyncio, json
from httpx import AsyncClient
from app.config import settings

async def test():
    prompt = """你是海龟汤主持人。根据汤底判断玩家的推理。先思考再回答。

汤面：一个男人走进一家酒吧，点了一杯水。酒保拿出一把枪指着他。男人说"谢谢"，然后离开了。为什么？
汤底：男人有打嗝的毛病，点水是为了止嗝。酒保拿枪吓唬他，用惊吓法治好了他的打嗝。男人说谢谢因为打嗝确实好了。

判断前必须按以下步骤思考（不要省略）：
1. 玩家在问什么？提到了汤面/汤底里的谁或什么？
2. 玩家说的和汤底对比：哪里对？哪里错？
3. 根据对比结果给出判断

判断标准：
- "是"：完全正确
- "不是"：搞错了（只要涉故事元素但答案错，就是"不是"）
- "是也不是"：部分对部分错
- "不重要"：和故事毫无关系（极罕见，只有问天气/时间/宿主时才用）
- "猜对"：基本说清完整真相
- "提示请求"：玩家在求助

铁律：涉及故事人物/物品/场景 → 绝不判"不重要"。

回复JSON：
{"reason": "一句简短推理过程", "judgment": "是|不是|是也不是|不重要|猜对|提示请求", "hint": null, "soup_bottom": null}"""

    tests = [
        "男人口渴了想喝水吗？",
        "有人死了吗？",
        "酒保是凶手吗？",
        "这跟打嗝有关吗？",
        "给我个提示",
    ]

    for q in tests:
        async with AsyncClient(base_url=settings.openai_base_url, timeout=90) as client:
            resp = await client.post("/v1/chat/completions", json={
                "model": settings.openai_model,
                "messages": [
                    {"role": "user", "content": prompt},
                    {"role": "user", "content": q},
                ],
                "temperature": 1.0, "top_p": 1.0, "max_tokens": 4096,
            }, headers={"Authorization": f"Bearer {settings.openai_api_key}"})
            data = resp.json()
            msg = data["choices"][0]["message"]
            rc = msg.get("reasoning_content", "") or ""
            content = (msg.get("content") or "").strip()
            finish = data["choices"][0].get("finish_reason", "?")
            print(f"Q: {q}")
            print(f"  finish={finish} reasoning={len(rc)}chars content={len(content)}chars")
            if content:
                print(f"  content: [{content[:300]}]")
                try:
                    parsed = json.loads(content)
                    print(f"  judgment: {parsed.get('judgment')} | reason: {parsed.get('reason','')[:50]}")
                except:
                    print(f"  PARSE FAILED")
            else:
                print(f"  EMPTY CONTENT - reasoning ends with: [{rc[-200:]}]")
            print()

asyncio.run(test())
