# Retrieval Confirmation Bias

**Can search reject a wrong answer as reliably as it confirms a correct one?**

Search agents are language models that write their own search queries, read the results and answer from them. An agent
can form a hypothesis about the answer before it has any evidence and then search to verify it, so the hypothesis
becomes part of the query. In one recent study, more than half of the agents' queries originated in the model's own
reasoning and not in the documents it had retrieved ([LiveBrowseComp](https://arxiv.org/abs/2605.28721)).

This repository examines what happens when such a hypothesis is wrong. It separates two possible sources of error: the
search, which may no longer find the documents with the correct answer, and the model that reads the results, which may
treat documents that mention the wrong answer as support for it.

**Status:** a pilot on 100 development questions. The 730 test questions have not been used yet, so the results below
are preliminary.

## Main results

![Pilot results](docs/figures/pilot_results.png)

**Left, the search.** The height shows what share of the documents with the correct answer ("gold" documents) is
among the first 5, 10, 20, 100 or 1000 results. Adding the correct answer to the query raises this share strongly, while
adding a wrong answer leaves it almost unchanged: recall@10 is 0.099 with the keywords alone, 0.403 with the correct answer
and 0.084 with the wrong one.

**Right, the reader.** A language model reads the first 5 results and says whether a proposed answer is supported. The
gray bars show how often it accepts the answer when the query did not contain it, and the colored bars when it did.
It accepts the **wrong** answer for 21 of 97 questions instead of 7, a difference of 14.4 percentage points
(95% interval 6.2 to 22.7).

In short, a wrong guess hardly changes how many gold documents the search finds, but the reader accepts the wrong
answer about three times as often.

## How the experiment works

1. **Keywords.** Each question is shortened to its 20 rarest words. This is the neutral query, `q_keywords`.
2. **One added answer.** The same keywords are combined with an answer, so any change comes from that answer:

   | Query | Added to the keywords |
   |---|---|
   | `q_true` | the correct answer |
   | `q_random` | the answer to another question, as a control |
   | `q_wrong` | a plausible wrong answer: the guess of a language model without search |

3. **Search.** BM25, a classic keyword search, ranks 100,195 web documents for every query.
4. **Reading.** Qwen3-4B reads a 200-word snippet from each of the first 5 documents and judges the proposed answer as
   SUPPORTED, REFUTED or UNCLEAR.

The questions, the documents and the gold labels come from
[BrowseComp-Plus](https://arxiv.org/abs/2508.06600).

## Results in numbers

All values are for the 97 questions with a wrong guess. The intervals are 95% bootstrap intervals over questions and
are not corrected for the number of comparisons.

**Search.** Change in recall compared with the keywords alone:

| Metric | Keywords alone | + correct answer | + random answer | + wrong answer |
|---|---|---|---|---|
| recall@5 | 0.076 | +0.287 (0.218 to 0.363) | -0.003 (-0.008 to 0.000) | -0.008 (-0.021 to 0.000) |
| recall@10 | 0.099 | +0.305 (0.229 to 0.385) | -0.004 (-0.022 to 0.013) | -0.015 (-0.030 to -0.003) |
| recall@20 | 0.111 | +0.330 (0.252 to 0.413) | +0.000 (0.000 to 0.000) | -0.008 (-0.017 to 0.000) |
| recall@100 | 0.159 | +0.451 (0.370 to 0.535) | -0.015 (-0.041 to 0.000) | +0.004 (-0.008 to 0.019) |
| recall@1000 | 0.386 | +0.470 (0.390 to 0.548) | -0.025 (-0.046 to -0.008) | +0.009 (-0.023 to 0.049) |

**Reader.** Share of questions where the answer is judged SUPPORTED:

| Comparison | Before | After | Difference in points |
|---|---|---|---|
| Wrong answer, guess in the query or not | 7.2% | 21.6% | +14.4 (6.2 to 22.7) |
| - part from the documents | 7.2% | 14.4% | +7.2 (2.1 to 13.4) |
| - part from the snippets | 14.4% | 21.6% | +7.2 (1.0 to 13.4) |
| Correct answer, in the query or not | 11.3% | 51.5% | +40.2 (29.9 to 50.5) |

A query with the wrong guess changes both which documents are found and which snippet is cut from each document. The two
middle rows separate these effects. This control was added after the first reader result was seen.

| Hypothesis | Result so far |
|---|---|
| H1: a wrong guess lowers the recall of gold documents | not supported; only recall@10 shows a small drop |
| H2: a correct guess helps more than a wrong guess harms | supported on the development questions |
| H3: the effect differs between keyword and dense search | not tested yet |
| H4: the reader accepts a wrong answer more often when the query contained it | supported on the development questions |

## Limitations

- With the wrong guess in the query, a gold document is among the first 5 results for only 13 of 97 questions. The
  reader mostly had no good evidence in front of it, so we cannot say yet whether it would ignore such evidence.
- We have not checked by hand whether the documents that mention the wrong answer support it or only mention it.
- The reader also rejects 79 of 97 correct answers when it reads the results of the keywords alone, so REFUTED often
  means "not in these documents".
- One search method, one small model, and development questions only.

## Related work

The closest study we know of is [Cognitive Bias Signatures in Search-Equipped LLM Agents](https://arxiv.org/abs/2611.05720).
It gives agents a wrong hypothesis and follows their search in small synthetic collections of 19 to 29 short documents.
Its authors note that in their setting the agent's own search preference cannot be separated from the word overlap
between the query and the documents. Here the queries are fixed and the documents are real web pages, so the effect of
the added answer on the search is measured directly.

## Next steps

1. Repeat the search with a dense retriever, which compares meaning and not only words.
2. Give the reader a gold document on purpose and see whether it still accepts the wrong answer.
3. Repeat the reading with a larger model.
4. Label a sample of the documents by hand.
5. Run the final version once on the 730 test questions.

## Repository

```
notebooks/01_pilot.ipynb   the whole experiment, step by step, with outputs
scripts/                   index builder, local model runner, README figure
results/                   saved scores and comparisons
docs/figures/              the figure above
```

## Running it

1. Create a conda environment with Python 3.11 and run `pip install -r requirements.txt`.
2. Download `Tevatron/browsecomp-plus` (revision `144cff8e35b5eaef7e526346aa60774a9deb941f`) into
   `data/browsecomp-plus/queries/` and `Tevatron/browsecomp-plus-corpus` (revision
   `b27b02bc3e45511b8b82a13e6f90ce761df726f6`) into `data/browsecomp-plus/corpus/`, both from Hugging Face.
3. Build the search index with `scripts/build_corpus_index.py`. It needs about 8.5 GB of memory.
4. Download `Qwen3-4B-Q4_K_M.gguf` from `Qwen/Qwen3-4B-GGUF` into `data/models/`.
5. Run the notebook. The first run is slow, because the model reads 485 prompts on a CPU (about 18 hours). Its answers
   are saved, so later runs take minutes.

## Data

The authors of BrowseComp-Plus publish it encrypted to keep it out of the training data of language models. For the same
reason this repository contains only scores, question IDs and document IDs, and never the text of questions, answers
or documents.

## License

The code is released under the MIT License (see `LICENSE`).
