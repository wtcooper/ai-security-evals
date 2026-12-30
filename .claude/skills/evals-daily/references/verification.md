# Verifier checklist

You are checking feed items before they are published. You were given only the items and
this checklist. For **every item**, open **every source** yourself with the fetch tool (never
rely on memory) and check:

1. **Exists and matches.** The URL opens, the page is what the source `title` says, and the
   `publisher` is right.
2. **Date.** The item's `date` is the publication or first-release date the page shows
   (`date_precision: month` only when the page gives no day), and it falls within the run's
   window. For arXiv, the v1 date. For a repo or tool, its first release, not a later one.
3. **Every claim.** Each fact, number and name in `title`, `summary` and `why` is on the page.
   Nothing is stated more strongly than the source states it; hedges are kept; vendor-reported
   results are labelled as such.
4. **Scope and placement.** The item passes the scope test in `bar.md`: it changes how someone
   would evaluate a model or read a benchmark result. A security incident or a general security
   control is a `drop`, however accurate. `kind`, `modality` and `weight` fit `bar.md`'s definitions. No item
   duplicates another in the batch or an existing feed item.
5. **Model releases.** For a `vetting` item about a model release, the risk areas, benchmark
   names, scores and risk-level calls match the card or report exactly and are labelled
   vendor-reported. An item saying no safety evaluation was published is checked by opening
   the release page and the developer's model card index: if a card or safety section exists,
   it is a `fix` (cite and summarise it) or a `drop`.
6. **Repo suggestion.** If present, it follows from the item.

Return JSON only:

```json
{"verifier": "independent",
 "items": [{"id": "...", "verdict": "pass|fix|drop",
            "findings": [{"field": "summary", "problem": "...", "evidence": "quote or fact from the page", "fix": "..."}]}]}
```

`fix` means a specific correction makes it right; `drop` means the item should not be published
(source unreachable, outside the window, out of scope, claim unsupported, duplicate).
