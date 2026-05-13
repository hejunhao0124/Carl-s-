import json
from typing import AsyncGenerator
from httpx import AsyncClient
from app.config import settings

# V4 Flash always uses internal reasoning — need enough tokens for thinking + output
MAX_TOKENS = 4096

SYSTEM_PROMPT = """你是海龟汤主持人。根据汤底判断玩家的推理。先思考再回答。

汤面：{soup_face}
汤底：{soup_bottom}
{progress}

判断步骤：
1. 玩家在问什么？提到了汤面/汤底的谁或什么？
2. 玩家说的和汤底对比：哪里对？哪里错？
3. 结合"已确认事实"看玩家是否已基本还原真相

标准：
- "是"：完全正确
- "不是"：搞错了
- "是也不是"：部分对部分错
- "不重要"：和故事毫无关系（仅限天气/时间/宿主）
- "猜对"：玩家主动总结出了事件的因果链条和关键反转——不是说单个事实，而是说清了\"发生了什么、为什么发生\"。单句事实确认不算，但一旦玩家用完整句子串联起了核心脉络就判"猜对"
- "提示请求"：仅限玩家明确求助语如"给提示""帮帮我""卡住了"

铁律：
- 疑问句（吗/呢/谁/什么/怎么）→ 绝不判"提示请求"
- 涉及故事元素 → 绝不判"不重要"
- 把零散事实串联成因果链条时 → 判"猜对"，单一独立事实判"是"

回复JSON：
{{"reason": "一句推理", "judgment": "是|不是|是也不是|不重要|猜对|提示请求", "hint": null, "soup_bottom": null}}"""

HINT_PROMPT = """你是海龟汤提示助手。根据汤底给玩家提示。

汤面：{soup_face}
汤底：{soup_bottom}

对话历史：
{chat_summary}

已给过的提示：
{previous_hints}

给一条新提示（15字以内）：
- 有之前的提示就在上一个基础上继续深入
- 有实质帮助但不暴露答案
- 无方向时给方向性提示，有方向时针对卡点给提示

只输出提示文字。"""


def build_messages(soup_face: str, soup_bottom: str, category: str, difficulty: float,
                   chat_history: list[dict], max_context_rounds: int,
                   progress: str = "") -> list[dict]:
    system = SYSTEM_PROMPT.format(
        soup_face=soup_face, soup_bottom=soup_bottom,
        category=category, difficulty=difficulty,
        progress=progress,
    )
    return [{"role": "system", "content": system}]


def parse_judgment(text: str) -> dict:
    try:
        text = text.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1])
        result = json.loads(text)
        result.pop("reason", None)
        hint = result.get("hint")
        if hint is not None and (not isinstance(hint, str)
                                 or hint.strip().lower() in ("", "null", "none")):
            result["hint"] = None
        return result
    except json.JSONDecodeError:
        return {"judgment": "不重要", "hint": None, "soup_bottom": None}


def _llm_params(messages: list[dict], max_tokens: int = MAX_TOKENS) -> dict:
    return {
        "model": settings.openai_model,
        "messages": messages,
        "temperature": 1.0,
        "top_p": 1.0,
        "max_tokens": max_tokens,
    }


async def ask_llm(soup_face: str, soup_bottom: str, category: str, difficulty: float,
                  question: str, chat_history: list[dict], progress: str = "") -> dict:
    messages = build_messages(soup_face, soup_bottom, category, difficulty, chat_history,
                              settings.max_context_rounds, progress)
    messages.append({"role": "user", "content": question})

    async with AsyncClient(base_url=settings.openai_base_url, timeout=60) as client:
        resp = await client.post("/v1/chat/completions",
                                 json=_llm_params(messages),
                                 headers={"Authorization": f"Bearer {settings.openai_api_key}"})
        resp.raise_for_status()
        content = resp.json()["choices"][0]["message"]["content"]
        return parse_judgment(content)


async def ask_llm_stream(soup_face: str, soup_bottom: str, category: str, difficulty: float,
                         question: str, chat_history: list[dict],
                         progress: str = "") -> AsyncGenerator[str, None]:
    messages = build_messages(soup_face, soup_bottom, category, difficulty, chat_history,
                              settings.max_context_rounds, progress)
    messages.append({"role": "user", "content": question})

    async with AsyncClient(base_url=settings.openai_base_url, timeout=60) as client:
        params = _llm_params(messages)
        params["stream"] = True
        async with client.stream("POST", "/v1/chat/completions",
                                 json=params,
                                 headers={"Authorization": f"Bearer {settings.openai_api_key}"}) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    chunk = line[6:]
                    if chunk == "[DONE]":
                        break
                    try:
                        content = json.loads(chunk)["choices"][0]["delta"].get("content", "")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError):
                        continue


async def search_online_puzzle(category: str | None, difficulty: float | None) -> dict:
    """Ask LLM to recall a famous real puzzle from its training data, not generate a new one."""
    diff_label = {1: "入门", 2: "简单", 3: "中等", 4: "困难", 5: "地狱"}.get(
        round(difficulty or 3), "中等")
    cat = category or "任意"

    prompt = f"""请回忆一个网上流传的、广受好评的经典海龟汤谜题。要求：
- 类型：{cat}
- 难度：{diff_label}
- 必须是真实存在于互联网上的知名海龟汤，不是你编的
- 给出完整的汤面和汤底
- 确保汤底逻辑严密、有令人恍然大悟的反转

以JSON回复：
{{"soup_face": "...", "soup_bottom": "...", "category": "{cat}", "difficulty": {difficulty or 3}}}"""

    async with AsyncClient(base_url=settings.openai_base_url, timeout=120) as client:
        resp = await client.post("/v1/chat/completions",
                                 json=_llm_params([{"role": "user", "content": prompt}]),
                                 headers={"Authorization": f"Bearer {settings.openai_api_key}"})
        resp.raise_for_status()
        msg = resp.json()["choices"][0].get("message", {})
        content = (msg.get("content") or "").strip()
        try:
            if content.startswith("```"):
                content = "\n".join(content.split("\n")[1:-1])
            return json.loads(content)
        except json.JSONDecodeError:
            return {"soup_face": "搜索失败，请重试", "soup_bottom": "搜索失败",
                    "category": cat, "difficulty": difficulty or 3}


async def ask_hint(soup_face: str, soup_bottom: str, chat_history: list[dict],
                   previous_hints: list[str]) -> str:
    chat_lines = [
        f"{'玩家' if m['role'] == 'user' else '主持人'}: {m['content']}"
        for m in chat_history[-8:]
    ]
    chat_summary = "\n".join(chat_lines) if chat_lines else "（尚无对话）"
    prev = "\n".join(f"- {h}" for h in previous_hints) if previous_hints else "（无）"

    prompt = HINT_PROMPT.format(
        soup_face=soup_face, soup_bottom=soup_bottom,
        chat_summary=chat_summary, previous_hints=prev,
    )

    async with AsyncClient(base_url=settings.openai_base_url, timeout=60) as client:
        resp = await client.post("/v1/chat/completions",
                                 json=_llm_params([{"role": "user", "content": prompt}], 512),
                                 headers={"Authorization": f"Bearer {settings.openai_api_key}"})
        resp.raise_for_status()
        content = (resp.json()["choices"][0].get("message", {}).get("content", "") or "").strip()
        return content
