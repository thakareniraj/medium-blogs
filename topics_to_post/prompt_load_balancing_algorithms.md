You are writing a Medium blog post for me. Follow the steps in order.

## Topic
"Load Balancing Explained: Why We Need It and How to Choose the Right Algorithm"

## What the post must cover
1. What load balancing is, in plain words.
2. Why it was needed: the problems with a single server (capacity ceiling, single point of failure, risky deploys, uneven load, geographic latency).
3. How a load balancer works: listener, server pool, health checks, session handling, and layer 4 vs layer 7.
4. The main algorithms. For each one, explain how it works, an example, strengths, weaknesses, and when it fails:
   - Static: round robin, weighted round robin, IP hash / source hash
   - Dynamic: least connections, weighted least connections, least response time, resource-based (CPU/memory)
   - Randomized: random, power of two choices
   - Key-based: consistent hashing, URL/header hash
   - Anything else your research shows is widely used (for example, algorithms in NGINX, HAProxy, Envoy or cloud load balancers). Check the official docs for exact names.
5. Which algorithm to use in which scenario, with concrete examples: identical stateless servers, mixed server sizes, long-lived connections (WebSockets), caches, sticky sessions, many load balancers acting independently, and LLM or GPU inference (requests with very different costs).
6. A decision guide (as an image) for choosing an algorithm.
7. Where load balancing doesn't help, and what to verify before choosing a tool or vendor.

Scope note: I already have a post on the theory behind load balancing (blogs/load_balancing_and_its_theorems.md). This post is about the concept, the need and the algorithm choice. Don't repeat that post's content. At most, link to its ideas in one or two sentences.

## Process (in this order)
1. **Read first:** read `skills_v3.md` completely, plus `topics_to_post/medium_formatting_guide.txt` and `tools/footer.md`. Follow all their rules. If anything conflicts, tell me.
2. **Deep research before writing:**
   - Use primary sources first: official docs (NGINX, HAProxy, Envoy, AWS/GCP/Azure load balancer docs, Kubernetes docs) and original papers where relevant.
   - Take facts-only notes, then close the sources and draft from the notes. No copied sentences, headings, analogies, examples or diagram layouts.
   - Record each source (URL and what you used it for). Mark anything you couldn't verify as unverified.
   - Never invent numbers, benchmarks, quotes, company setups or stories. A story must be marked hypothetical.
3. **Ask before assuming:** if any decision is unclear (audience level, length, whether to include code, which tools to name, image style, cover image, anything), stop and ask me with a short question list. Do not guess or fill gaps yourself. Ask before you start drafting, and again whenever something new comes up.
4. **Write the draft** using the `skills_v3.md` structure: title and subtitle, table of contents with working links (section 6a), "Before we start" opener, numbered sections with `---` dividers, a "where it doesn't fit" section, a closing with one next step, then the author footer from `tools/footer.md` (section 6b), then Author notes.
5. **Images:** 3 to 6 in-article images, all original, in the style defined in `skills_v3.md`. Give a generation prompt, caption, alt text and origin for each one. Never copy images, logos or screenshots. Generate the images, save them in `blogs/images/`, and check that they look right and the text isn't garbled. Use the same file extension in the post as the real files.
6. **Code:** only if short, labeled verified or illustrative, with no secrets. If you include a snippet, actually run it.
7. **Evaluator pass:** run the mandatory pass from `skills_v3.md` (section 13). List what you flagged, what you fixed and what's left for me.
8. **Build and test before finalizing:**
   - Save to `blogs/<post-name>.md` and run `python3 tools/md_to_medium_html.py blogs/<post-name>.md blogs/<post-name>.html`.
   - Confirm that the TOC links resolve, all images exist, no Author notes leaked into the HTML, and no raw Markdown symbols remain.
   - Scan for banned phrases and word count.
   - Report the real results. Say what you did not verify, for example whether the TOC links work inside Medium.
9. **Final reply:** the file paths, a short checklist of results, open questions for me, and a reminder that I should run a plagiarism checker and add my own real experience where marked.

## Rules that always apply
- Ask me instead of assuming.
- Don't claim anything is plagiarism-checked, benchmarked or verified unless you actually did it.
- Name the source for any specific claim.
- Be fair: include the weaknesses of every algorithm.
