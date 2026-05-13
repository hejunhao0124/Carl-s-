import asyncio, json, re
from httpx import AsyncClient
from app.config import settings

async def test():
    prompt = """请生成一个经典海龟汤谜题。直接输出JSON，不要用代码块，不要有任何前言后语。要求：类型悬疑，难度中等，有反转。

{"soup_face": "...", "soup_bottom": "...", "category": "悬疑", "difficulty": 3}"""

    async with AsyncClient(base_url=settings.openai_base_url, timeout=90) as client:
        resp = await client.post("/v1/chat/completions", json={
            "model": settings.openai_model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 1.0,
            "top_p": 1.0,
            "max_tokens": 4096,
        }, headers={"Authorization": f"Bearer {settings.openai_api_key}"})
        data = resp.json()
        choice = data["choices"][0]
        msg = choice.get("message", {})
        print(f"finish_reason: {choice.get('finish_reason')}")
        rc = msg.get("reasoning_content", "") or ""
        content = (msg.get("content") or "").strip()
        print(f"content len: {len(content)}, reasoning len: {len(rc)}")

        # Try to get content
        if not content:
            print("Content is empty!")
            # Try extracting JSON from reasoning
            match = re.search(r'\{[^{}]*"soup_face"[^{}]*\}', rc, re.DOTALL)
            if match:
                content = match.group()
                print(f"Extracted from reasoning: [{content[:300]}]")

        if content:
            try:
                if content.startswith("```"):
                    content = "\n".join(content.split("\n")[1:-1])
                parsed = json.loads(content)
                print(f"OK: face={parsed.get('soup_face','')[:40]}")
                print(f"OK: bottom={parsed.get('soup_bottom','')[:40]}")
            except json.JSONDecodeError as e:
                print(f"JSON parse failed: {e}")
                print(f"Content: [{content[:500]}]")

asyncio.run(test())
