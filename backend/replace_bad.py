"""Replace bad puzzles with LLM-generated ones"""
import asyncio, json
from app.services.llm_service import generate_puzzle

BAD_INDICES = [8, 11, 12, 24, 29, 30, 32, 33]  # 0-indexed

CATEGORIES = ['推理', '悬疑', '恐怖', '情感', '推理', '悬疑', '恐怖', '情感']
DIFFICULTIES = [3, 4, 2, 4, 3, 3, 5, 3]

async def main():
    seed_path = 'data/seed_puzzles.json'
    with open(seed_path, 'r', encoding='utf-8') as f:
        puzzles = json.load(f)

    print(f'Total puzzles: {len(puzzles)}')
    for i, idx in enumerate(BAD_INDICES):
        old = puzzles[idx]
        print(f'\nReplacing #{idx}: {old["soup_face"][:40]}...')
        print(f'  Category: {old["category"]}, Difficulty: {old["difficulty"]}')

        new = await generate_puzzle(CATEGORIES[i], DIFFICULTIES[i])
        print(f'  New face: {new.get("soup_face", "FAIL")[:40]}...')
        print(f'  New bottom: {new.get("soup_bottom", "FAIL")[:40]}...')

        if new.get("soup_face") != "生成失败":
            puzzles[idx] = {
                "soup_face": new["soup_face"],
                "soup_bottom": new["soup_bottom"],
                "difficulty": new.get("difficulty", DIFFICULTIES[i]),
                "category": new.get("category", CATEGORIES[i]),
                "hints": [],
                "source": "llm-generated"
            }
        else:
            print('  *** GENERATION FAILED, keeping old ***')

    with open(seed_path, 'w', encoding='utf-8') as f:
        json.dump(puzzles, f, ensure_ascii=False, indent=2)
    print(f'\nDone! {len(puzzles)} puzzles saved.')

asyncio.run(main())
