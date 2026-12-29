# SFT dataset shortlist

The first training mix for the 1B model is open for discussion. If you’re reviewing a dataset, name it in [issue #1](https://github.com/cervanteslabs/post-training/issues/1) so others can pick a different one.

| Task | Reviewed | Awaiting review | What to check |
|---|---|---|---|
| Conversation and instruction following | [ALIA-2606-SFT](datasets/alia-2606-sft.md), [smol-smoltalk](datasets/smol-smoltalk.md) | [OASST1 CA](https://huggingface.co/datasets/projecte-aina/oasst1_ca), [OASST2 GL](https://huggingface.co/datasets/proxectonos/oasst2_gl), [HiTZ Magpie EU](https://huggingface.co/datasets/HiTZ/Magpie-Llama-3.1-8B-Instruct-Filtered-translated-1M) | Rebuild OASST threads using `parent_id`. Check translations and language switches with native speakers. |
| Math and reasoning | [OpenMathInstruct-2](datasets/openmathinstruct-2.md), [ALIA’s translated OpenR1](datasets/alia-2606-sft.md) | — | Compare solution lengths by difficulty. Check that translated problems still make sense without diagrams. |
| Code generation | — | [Self-OSS-Instruct](https://huggingface.co/datasets/bigcode/self-oss-instruct-sc2-exec-filter-50k) | Test the Python answers independently. Check for duplicates under `self-oss-instruct` in smol-smoltalk. |
| Tool calling | [ALIA-2606-SFT-fc](datasets/alia-2606-sft-fc.md) | — | Verify third-party licenses/TDM; normalize xLAM schemas and review flagged arguments, language labels, and no-tool rows. |

## A possible first comparison

Does adding exact instruction following (EIF) examples help a 1B model meet constraints without hurting QA accuracy?

[BSC’s distribution table](https://huggingface.co/datasets/BSC-LT/ALIA-2606-SFT) lists 69,375 FineWeb-Edu QA conversations across Spanish, Catalan, Galician and Basque. Spanish WildChat adds 15,189 conversations. This leaves a gap in everyday dialogue for the other three languages.

ALIA also has 18,695 EIF examples in those languages before filtering. We could train once on QA and chat, then repeat from the same base checkpoint with some examples replaced by EIF (`task == "eif"`). Keep the number of assistant tokens per language fixed. Where possible, compare EIF examples with their original counterparts to control for differences in topic and difficulty. For each language, measure QA accuracy and how often the model meets constraints such as ending with a required phrase.

## Before training

- Pin source revisions and check each component’s license. Keep source IDs so we can trace translations and synthetic variants.
- Inspect prompts and replies for missing context, personal data and unwanted assistant identities. Measure token lengths with the target chat template. Report how many complete conversations fit.
- Keep each prompt, its EIF variants and translations in the same split. Check for near-duplicates across sources and against held-out benchmarks. For [MGSM](https://arxiv.org/abs/2210.03057), check the English GSM8K originals as well as the translations.
- Include newer benchmarks in the overlap check. Omni-MATH came out after training, yet [NVIDIA found about 1.4% of its test questions in OpenMathInstruct-2](https://arxiv.org/html/2410.01560v2) (Table 4, note 7).
