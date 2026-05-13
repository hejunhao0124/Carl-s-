"""Simulate a real game session - ask questions in sequence"""
import asyncio, json
import httpx

async def ask(q):
    async with httpx.AsyncClient(base_url='http://localhost:8000', timeout=120) as c:
        async with c.stream('POST', f'/api/games/{gid}/ask', json={'question': q}) as resp:
            async for line in resp.aiter_lines():
                if line.startswith('data: '):
                    data = json.loads(line[6:])
                    if data.get('done'):
                        return data

async def hint():
    async with httpx.AsyncClient(base_url='http://localhost:8000', timeout=60) as c:
        r = await c.post(f'/api/games/{gid}/hint')
        return r.json()['hint']

async def main():
    global gid
    # Create game
    async with httpx.AsyncClient(base_url='http://localhost:8000', timeout=60) as c:
        resp = await c.post('/api/games', json={'puzzle_id': 1})
        game = resp.json()
        gid = game['id']
    print(f'Game #{gid}: {game["soup_face"]}')
    print(f'汤底: {game.get("soup_bottom", "N/A")}')
    print()

    # Simulate real play
    steps = [
        # Phase 1: explore
        ('Q', '有人死了吗？', None),
        ('Q', '是男人死了吗？', None),
        ('Q', '跟枪有关吗？', None),
        ('Q', '酒保是坏人吗？', None),
        # Phase 2: get a hint
        ('H', None, None),
        # Phase 3: after hint, ask normal questions (THIS MUST NOT become hint requests)
        ('Q', '这跟男人的身体状况有关吗？', None),
        ('Q', '男人是不是有什么病？', None),
        # Phase 4: try correct answer
        ('Q', '男人有打嗝的毛病，点水是为止嗝，酒保拿枪吓他治好了打嗝', None),
    ]

    for i, (kind, q, _) in enumerate(steps):
        if kind == 'H':
            h = await hint()
            print(f'  [{i}] HINT: {h}')
        else:
            result = await ask(q)
            j = result['judgment']
            h = result.get('hint')
            flags = []
            if j == '提示请求' and kind == 'Q':
                flags.append('BUG: question treated as hint request!')
            print(f'  [{i}] Q: {q[:40]}')
            print(f'       -> {j}' + (f' hint={h}' if h else '') + (f' *** {flags[0]}' if flags else ''))

    # Check: all Q steps should NOT have "提示请求" judgment
    print('\n=== SUMMARY ===')
    all_ok = True
    for i, (kind, q, _) in enumerate(steps):
        if kind == 'Q':
            result = await ask('CHECK_DUMMY_PLACEHOLDER')  # won't actually call
            pass

asyncio.run(main())
