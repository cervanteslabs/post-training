# ALIA-2606-SFT-fc

[Hugging Face](https://huggingface.co/datasets/BSC-LT/ALIA-2606-SFT-fc) — pinned revision `9fd77e3ec61183516a564c7e687197a613aeef21`.

Function-calling SFT mixture released by the Barcelona Supercomputing Center (BSC). We ran a CPU-only audit over all 22 Parquet shards (no tokenizer or GPU).

| Property | Details |
|---|---|
| Size | 818,405 rows in one `train` split |
| Languages | `en` 733,921; `mix` 72,038; `es` 12,446. No separate `ca`, `va`, `gl`, `eu`, or `pt` labels. |
| License | CC BY 4.0 declared for the collection (and for `Salesforce/xLAM`). Verify each third-party subset before use. |
| Generator | Card declares DeepSeek-V3-0324 for the in-house synthetic portion. Third-party generators are not confirmed; verify before use. |
| TDM / robots.txt | No dataset-specific TDM reservation found in the card. Hugging Face's global `robots.txt` allows crawling, which is not a license. |
| Personal data | Possible (not confirmed): regex hits flagged 91,053 email-like, 2,317 Spanish-DNI-like, 113 phone-like, and 12 IBAN-like rows. |

## Measured subsets

| `dataset_name` | Rows | `lang` | `dataset_name` | Rows | `lang` |
|---|---:|---|---|---:|---|
| `interactive_agent_v2` | 222,704 | `en` | `when2call-sft` | 14,800 | `en` |
| `toucan-sft` | 119,079 | `en` | `xitxat-fc` | 12,446 | `es` |
| `main` | 105,347 | `en` | `tool-ace` | 11,068 | `en` |
| `glaive-fc-v2` | 102,891 | `en` | `bsc-fc-v2` | 10,324 | `mix` |
| `tool-mind` | 84,200 | `en` | `bsc-fc-v1` | 7,891 | `mix` |
| `xlam-fc-60k` | 59,800 | `en` | `tool_calling_v2` | 8,243 | `en` |
| `glm5_1_multilingual_stem` | 53,823 | `mix` | `search_v2` | 5,789 | `en` |

## Audit results

| Measure | Count |
|---|---:|
| Conversations with declared tools / without declared tools | 621,782 / 196,623 |
| Conversations with emitted tool calls | 529,028 |
| Rows with declared tools and no tool call (restraint signal) | 92,740 |
| Rows without declared tools and no tool call (plain chat/QA) | 196,622 |
| Remaining edge-case rows (14 `tool-ace` `tool_calls: "[]"`, 1 empty `glaive-fc-v2`) | 15 |
| Parsed tool calls | 1,406,147 |
| Malformed argument JSON (calls / rows) | 1,109 / 935 |
| Missing call name / non-object arguments (calls) | 87 / 10 |
| Rows: type mismatch / missing required / extra arg / unknown tool | 4,355 / 3,043 / 2,640 / 869 |
| Valid declarations / normalized flat xLAM maps | 5,690,750 / 166,244 |
| Declarations missing `parameters` object / duplicate tool names | 6,296 / 801 |

- **Lengths (characters, not tokens):** median 4,443, p95 13,488, p99 39,345, max 281,027. **431,702** rows exceed 4,096 characters.
- **Overlap and duplicates:** Exact whitespace-normalized conversation overlap against pinned `BSC-LT/ALIA-2606-SFT` (`0b5126c289d0ffe86a7e5b51609741ea9424ce37`) is **0** with no shared `dataset_name`. **52,996** rows share duplicate IDs.
- **Assistant identities (regex heuristics, not confirmed):** `Claude` 1,080, `ChatGPT` 853, `Gemini` 448, `DeepSeek` 224, `ALIA` 10.

## Sample observations

Zero-based global row indices from a manual check of controls and flagged rows:

- **Controls:** `0` (`main`, no tools), `1` (`interactive_agent_v2`), `6` (`bsc-fc-v1`, `mix`, Spanish calls), `27` (`glm5_1_multilingual_stem`, no tools), `83` (`xitxat-fc`, `es`).
- **Schema normalization:** `25` (`xlam-fc-60k`) uses nonstandard flat annotations; `2735` (`xlam-fc-60k`) has an unsupported schema type; `46` (`bsc-fc-v2`) mixes languages under `mix`.
- **Defects:** `18` (`xitxat-fc`, list for string `meal_plan`) and `977` (`xitxat-fc`, 4 type mismatches); `39` (`toucan-sft`, unknown `search_wallpapers`) and `320` (`tool-ace`, unknown tools); `208` and `376` (`toucan-sft`, malformed JSON args); `98` (`tool-mind`, type mismatches) and `217` (`tool-mind`, missing required `id`); `405` (`glaive-fc-v2`, missing required arg); `1697` and `1949` (`xlam-fc-60k`, type mismatches on `height` and `longitude`).
- **Remaining 15 rows:** `14` `tool-ace` rows (`en`, with declared tools) store `tool_calls: "[]"` (literal empty JSON array string), so they parsed as 0 calls and missed our `no_call` filter (`None` or `""`); 13 also have `content: None` on the final assistant message (e.g. `48912`, `58040`, `704226`) and 1 (`630880`) has a normal text answer. `1` `glaive-fc-v2` row (`723521`) has no declared tools, no tool calls, and `content: ""`. Filter out the 14 rows with empty assistant responses before training.

## Recommendation

Keep this dataset **under review**, not cleared for training. Before using it for a 1B model, verify each third-party subset's license, TDM status, and generation provenance; normalize flat xLAM schemas before filtering; manually check flagged Spanish, personal-data, and identity rows; and measure true token lengths with the target chat template.
