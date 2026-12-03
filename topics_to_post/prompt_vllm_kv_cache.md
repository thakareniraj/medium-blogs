You are writing a Medium blog post for me. Follow the steps in order.

## Topic
"vLLM and PagedAttention Explained: How Paging Solves LLM KV-Cache Memory Waste"

## Audience and Length
- **Audience:** Beginner-to-intermediate developers who have called an LLM API (or run an open-weight model), not ML systems researchers. Define every new term (KV cache, prefill vs. decode, internal/external fragmentation, block table, copy-on-write) in half a sentence on first appearance. Zero heavy math—use analogies and concrete token/slot numbers.
- **Length:** Standard `skills_v4.md` target of **1,800–2,500 words** (tight, scannable, zero fluff).

## What the post must cover
1. **What the KV cache and PagedAttention are:** plain-language explanation, a formal block-quote definition, and an everyday analogy (e.g., reserving a whole banquet hall for a party that might only have 5 guests vs. assigning small 4-seat tables as guests arrive).
2. **Why KV cache becomes the bottleneck:** briefly explain prefill vs. decode and why LLMs cache past Key/Value vectors so they don't recompute them for every new token, then explain why KV cache grows dynamically and unpredictably per request.
3. **The 3 sources of memory waste in naive serving** (from Kwon et al., SOSP 2023):
   - **Internal fragmentation** (over-allocating a contiguous chunk up to `max_seq_len` when most replies are much shorter).
   - **Reserved slots** for future tokens that sit idle while blocking other requests.
   - **External fragmentation** (scattered free gaps too small for a new contiguous request).
   Include a clearly marked hypothetical scenario showing a GPU running out of room for new users even while most allocated memory sits empty.
4. **How PagedAttention solves it (OS virtual memory for LLMs):**
   - Splitting KV cache into fixed-size **KV blocks** (e.g., 16 tokens per block) allocated on demand.
   - **Logical-to-physical block tables** allowing non-contiguous physical storage on GPU.
   - Why external fragmentation drops to zero and internal fragmentation shrinks to at most one partial trailing block.
5. **Memory sharing & Copy-on-Write (CoW):** parallel sampling, beam search, and shared system prompts pointing to the same physical blocks until tokens diverge.
6. **Brief section on Automatic Prefix Caching (APC) in vLLM:** how reusing KV blocks across *different* requests with the same system prompt or few-shot prefix cuts prefill work and memory. Verify current vLLM doc details before naming flags.
7. **One short, runnable Python simulation (<30 lines):** actually run and verified, comparing contiguous max-length allocation waste vs. paged fixed-size block allocation across requests of varied lengths. Label clearly as a toy simulation.
8. **Throughput impact & honest trade-offs (where PagedAttention doesn't help):**
   - Attribute the paper's 2×–4× throughput claim strictly to Kwon et al. (2023) without inventing your own benchmarks.
   - Where it doesn't solve everything: block-table indirection overhead, compute-bound long-prefill bottlenecks, single-user local inference (batch size 1), and preemption/swapping under extreme bursts.
9. **What to verify before using vLLM in production:** GPU VRAM sizing (`gpu_memory_utilization`), block size & max model length, whether prefix caching helps your prompt structure, and KV cache eviction/preemption metrics.

## Process (in this order)
1. **Read first:** read `skills_v4.md`, `topics_to_post/medium_formatting_guide.txt`, and `tools/footer.md` completely. Follow all their rules. If anything conflicts, stop and tell me.
2. **Deep research before writing:**
   - Use primary sources first: the original paper (*"Efficient Memory Management for Large Language Model Serving with PagedAttention"*, Kwon et al., SOSP 2023 / arXiv:2309.06180) and official vLLM documentation (`docs.vllm.ai`) for PagedAttention and Automatic Prefix Caching.
   - Take facts-only notes, then close the sources and draft from the notes. No copied sentences, headings, analogies, examples, or diagram layouts from the paper or docs.
   - Record every source (URL and what you used it for) in Author notes. Mark anything you couldn't verify as unverified.
   - Never invent numbers, benchmarks, quotes, or stories. Any story must be marked hypothetical.
3. **Ask before assuming:** if any decision is unclear (specific target filename, exact vLLM flags, diagram choices), stop and ask me a short question list before drafting, and again whenever a new ambiguity comes up.
4. **Write the draft** following `skills_v4.md`: title (<70 chars) + subtitle, clickable table of contents (section 6a), "Before we start" opener, numbered sections with `---` dividers, a "where it doesn't fit" section, closing with one concrete next step, verbatim author footer from `tools/footer.md` (section 6b), then Author notes.
5. **Images (Rich Tech Editorial style — animated GIFs + static PNGs):**
   - Generate **4 to 5 in-article visuals** plus **one 2:1 cover image** into a dedicated folder `blogs/images_vllm/` (with editable SVG/HTML sources in `blogs/images_vllm/src/`).
   - Use **animated looping GIFs** (`1200×675`, rendered via headless Chrome + `scratch/pngs_to_gif.swift`) for dynamic data-flow/memory concepts:
     1. `vllm_kv_growth.gif` — How KV cache grows token-by-token during decode and why contiguous pre-allocation wastes huge chunks (internal + external fragmentation).
     2. `vllm_paged_attention.gif` — Live logical-to-physical block-table mapping: tokens filling 16-token KV blocks and mapping to non-contiguous physical GPU blocks on demand.
   - Use **crisp 2× retina static PNGs** (`1600×900`, and `1600×800` for cover) for structural comparisons:
     3. `vllm_cow_sharing.png` — Copy-on-Write memory sharing across parallel outputs / shared prefix until divergence.
     4. `vllm_decision_guide.png` — When PagedAttention & Prefix Caching help vs. when you don't need them.
     5. `vllm_cover.png` — 2:1 editorial Medium cover image (title + subtitle + clean visual metaphor of scattered GPU memory blocks neatly indexed by a page table).
   - Follow the `skills_v4.md` Section 7 visual system (light grid/dot canvas, crisp layered cards, deep navy/teal/coral/amber accents, `Avenir Next` / `Menlo` / local `Patrick Hand` fonts, zero AI-art clichés). Visually inspect every PNG and GIF keyframe for overlaps or clipping before finalizing.
6. **Code:** short (<30 lines), runnable, actually executed, no secrets, clearly labeled as a toy simulation.
7. **Evaluator pass:** run the mandatory pass from `skills_v4.md` (section 13). List what you flagged, what you fixed, and what remains for me.
8. **Build and test before finalizing:**
   - Save to `blogs/vllm_paged_attention_kv_cache.md` and run `python3 tools/md_to_medium_html.py blogs/vllm_paged_attention_kv_cache.md blogs/vllm_paged_attention_kv_cache.html`.
   - Confirm all TOC links resolve, all image/GIF files exist, the author footer and `mailto:` link are present, no Author notes leaked into the HTML, and no raw Markdown symbols (`**`, `##`) remain.
   - Scan for banned phrases and check word count (1,800–2,500 target).
   - Report real test results and explicitly state what wasn't verified (such as whether Medium keeps in-page TOC anchor links after pasting).
9. **Final reply:** share file paths, verified vs. unverified checklist, evaluator pass summary, and reminder to run a plagiarism checker and add my real experience where marked.

## Rules that always apply
- Ask me instead of assuming.
- Never claim anything is plagiarism-checked, benchmarked, or verified unless you actually did it.
- Name the source for any specific claim.
- Be fair: cover the overhead and limits of PagedAttention too.
