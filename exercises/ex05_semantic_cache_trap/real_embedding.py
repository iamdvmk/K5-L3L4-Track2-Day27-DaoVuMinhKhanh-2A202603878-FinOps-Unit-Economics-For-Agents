"""Bài 5 · Câu 4: đo bẫy near-miss với embedding thật (Gemini).

Cần biến môi trường GEMINI_API_KEY. Chạy từ thư mục exercises/:
    python ex05_semantic_cache_trap/real_embedding.py

Không import semantic_cache.py (file đó chạy demo ngay khi import),
nên hàm get_embedding được chép lại ở đây.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from google import genai

from trap import embed, entity_guard, load_pairs, score_pairs, sweep

MODEL = "gemini-embedding-001"
THRESHOLDS = [0.80, 0.85, 0.90, 0.95, 0.97, 0.98, 0.99]
CACHE_FILE = HERE / "gemini_embeddings.json"   # lưu vector để chạy lại không tốn quota

api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    sys.exit("Chưa đặt GEMINI_API_KEY. PowerShell: $env:GEMINI_API_KEY = \"...\"")
client = genai.Client(api_key=api_key)

_cache: dict[str, list[float]] = {}
if CACHE_FILE.exists():
    _cache = json.loads(CACHE_FILE.read_text(encoding="utf-8"))


def get_embedding(text: str) -> np.ndarray:
    """Embedding Gemini, có cache ra file và retry khi bị giới hạn tốc độ."""
    if text not in _cache:
        for attempt in range(5):
            try:
                resp = client.models.embed_content(model=MODEL, contents=text)
                _cache[text] = list(resp.embeddings[0].values)
                break
            except Exception as e:  # thường là 429 rate limit ở free tier
                wait = 2 ** attempt * 5
                print(f"  lỗi API ({e.__class__.__name__}), thử lại sau {wait}s...")
                time.sleep(wait)
        else:
            raise RuntimeError(f"Không lấy được embedding cho: {text}")
        CACHE_FILE.write_text(json.dumps(_cache, ensure_ascii=False), encoding="utf-8")
    return np.array(_cache[text])


def group_range(scored, same_answer: bool) -> tuple[float, float]:
    vals = [s["similarity"] for s in scored if s["same_answer"] == same_answer]
    return min(vals), max(vals)


def print_table(title, scored):
    print(f"\n=== {title} ===")
    print(f"{'ngưỡng':>6} | {'hits':>4} | {'true':>4} | {'false':>5} | {'false-hit rate':>14} | với entity guard")
    plain = sweep(scored, THRESHOLDS)
    guarded = sweep(scored, THRESHOLDS, guard=entity_guard)
    for r, g in zip(plain, guarded):
        print(f"{r['threshold']:>6.2f} | {r['hits']:>4} | {r['true_hits']:>4} | {r['false_hits']:>5} | "
              f"{r['false_hit_rate']:>14.0%} | {g['hits']} hits, {g['false_hits']} false")
    nm_lo, nm_hi = group_range(scored, False)
    pp_lo, pp_hi = group_range(scored, True)
    print(f"near-miss  (KHÁC đáp án): {nm_lo:.3f} – {nm_hi:.3f}")
    print(f"paraphrase (cùng đáp án): {pp_lo:.3f} – {pp_hi:.3f}")
    if nm_hi < pp_lo:
        print("=> Hai nhóm TÁCH được: mọi ngưỡng trong khoảng "
              f"({nm_hi:.3f}, {pp_lo:.3f}] cho 0 false hit mà vẫn giữ mọi paraphrase.")
    else:
        print("=> Hai nhóm CHỒNG nhau: không ngưỡng nào vừa 0 false hit vừa giữ hết paraphrase.")


if __name__ == "__main__":
    pairs = load_pairs()
    offline = score_pairs(pairs)                      # character trigram
    print(f"Đang lấy embedding Gemini cho {len(pairs) * 2} câu...")
    real = score_pairs(pairs, embed_fn=get_embedding)

    print(f"\n{'trigram':>7} | {'gemini':>6} | {'nhãn':<12} | cặp")
    for o, r in sorted(zip(offline, real), key=lambda x: -x[1]["similarity"]):
        tag = "cùng đáp án" if r["same_answer"] else "KHÁC đáp án"
        print(f"{o['similarity']:>7.3f} | {r['similarity']:>6.3f} | {tag:<12} | {r['cached']}  ||  {r['incoming']}")

    print_table("Embedding offline (trigram)", offline)
    print_table(f"Embedding thật ({MODEL})", real)