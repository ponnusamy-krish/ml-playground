# How this playground teaches (and why)

Short version of the research, turned into rules every module and video follows.

## What the evidence says

**1. "Visual learner" is real as a preference, but pictures help everyone.**
Matching teaching to a person's preferred style (the "meshing hypothesis") has very little
support: a 2008 review by Pashler and colleagues found almost no studies showing it works, and a 2024
meta-analysis found matched instruction helped in only about a quarter of outcome measures.
What *is* well supported is **dual coding**: words and pictures go through different channels, and
using both together beats either alone, for every learner. So a visual-first design is the right call,
for a sturdier reason than learning styles.

**2. Mayer's multimedia principles** (200+ experiments, *Multimedia Learning*, 3rd ed.):

| Principle | Rule | Evidence strength |
|---|---|---|
| Multimedia | Words + pictures beat words alone | strong |
| Signaling | Highlight what matters right now | strong (26 of 28 tests, d ≈ 0.70) |
| Coherence | Cut decorative extras: music, tangents, clip art | strong |
| Temporal contiguity | Say it *while* it appears, not before or after | strong |
| Modality | Explain with spoken words, not on-screen paragraphs | strong |
| Segmenting | Short pieces with natural pauses beat one long stream | strong |
| Pre-training | Name the parts before showing the process | good |
| Personalization | Conversational "you", not textbook voice | good |
| Redundancy | Don't put the narration on screen as text too | weaker (d ≈ 0.10) |

**3. Video length matters.** Guo, Kim & Rubin (2014), 6.9 million edX viewing sessions: engagement
drops sharply after about 6 minutes. That is an
argument for short videos. We chose **about 10 minutes** anyway, because a beginner needs room for the
"why" and for worked numbers. To make up for it, every video is cut into chapters of 15 to 45 seconds
that can be watched separately, with two "pause and guess" moments and a recap halfway.

**4. Doing beats watching.** Watching feels like learning; recall and use build it. The strongest
effects in learning science come from **retrieval practice** (quizzing yourself), **spacing**
(revisiting after a gap), **generation** (guessing before being told, explaining in your own words)
and **worked examples** that fade into solving alone. Videos introduce; the playground makes it stick.

## Rules for modules

Order: **Predict → Watch → See (play) → Maths → Build with AI → Break → Check → Card.**

- Guess first (generation), then watch, then *play with the same picture* in the hub.
- Every symbol is introduced pointing at something already on screen.
- **Why before how**, everyday example before number, number before symbol. No undefined words.
- Notebooks: no hand-coding. Read finished code explained line by line, test it, then find planted
  mistakes on your own (a worked example that fades into independent checking).
- Quiz + teach-back after every module; spaced review every 3 modules.

## Rules for videos

1. **About 10 minutes**, built from 15–45 second chapters, one idea per chapter, each opening with why we need it.
2. **Narration carries the words; the screen carries the picture.** On-screen text only for labels,
   numbers and equations. Captions exist but are off by default.
3. **Sync to the sentence.** Each animation starts when the narration reaches it
   (the pipeline times animations per sentence).
4. **One colour code everywhere** (hub, notebooks, videos):
   blue = model / prediction, orange = error / loss, green = best / correct,
   purple = parameters (the knobs), white = data.
5. **Signal, then dim.** Highlight the thing being talked about; fade what isn't.
6. **Concrete before abstract:** a real example with numbers first, the symbol second.
7. **Name the parts first** (pre-training): data, model, knobs, before "training".
8. **No music, no decoration.** Calm, neutral voice at a relaxed pace, talking to "you".
9. **At least two "pause and predict" moments** per video, with a visible countdown, and one recap in the middle.
10. **End with the 3-line recap and a pointer to the hands-on part.**

## Sources

- [Pashler et al. (2008), Learning Styles: Concepts and Evidence](https://pubmed.ncbi.nlm.nih.gov/26162104/)
- [2018 mini-review of the meshing hypothesis, Frontiers in Psychology](https://pmc.ncbi.nlm.nih.gov/articles/PMC6113575/)
- [Clinton-Lisell & Litzinger (2024), learning styles meta-analysis](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2024.1428732/full)
- [Mayer, Research-based principles for designing multimedia instruction](https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf)
- [Mayer, Multimedia Learning (Cambridge)](https://www.buffalo.edu/catt/develop/theory/multimedia-learning.html)
- [Guo, Kim & Rubin (2014), How video production affects student engagement](https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf)
