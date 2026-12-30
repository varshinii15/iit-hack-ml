# Improving Logical Reasoning in a Small Language Model: Fine-Tuning Qwen3-1.7B on Diverse Puzzles

**Team Novaminds** (Mythili D, Srivarshini G, Subhasree LK) | Innov-AI-thon: Small Brain, Big Reasoning

A fine-tuned Qwen3-1.7B (1.72B parameters, Apache 2.0) for logic and aptitude puzzles.

## Idea
Fine-tuning on the provided data alone lowers the score on new puzzle types (0.245 → 0.213 in the starter kit). We try to prevent this in six ways.

1. **Breadth.** 41 new puzzle types besides the 8 provided families, plus harder versions of those 8. Stage 3 adds 14 more types (letter work, binary and Roman numbers, switches and others).
2. **Reasoning as a possibility table.** Puzzles about who is where come from one small engine. It writes down each deduction, and says so when it has to try an assumption. A puzzle is kept only if the table solves it completely, so its answer is unique.
3. **Two voices.** Some solutions come from our generators, others from the base model itself (only those with the correct answer).
4. **Strength dial.** We merge `base + s × change` and compare values of `s` on our local test set, which includes 8 puzzle types withheld from the training of notebooks 2 and 3.
5. **No skipped steps.** The organisers' seating, scheduling and letter-code solutions jump over steps. For the second training stage `explain.py` rewrites them so that every sum is written out. Questions and answers never change.
6. **Fixing measured gaps.** The third training stage targets what the second model got wrong. Example: it solved 0 of 13 'word to number' codes with 5 votes, because the training solutions stated each letter sum without working it out.

At inference the model answers each puzzle several times and the answers it wrote are put to a vote. Sampling stops early for a puzzle once one answer is three votes ahead.

## Results
**Submitted model against the others, on 960 puzzles that none of them trained on** (480 seen, 240 harder, 240 of six types written only for testing, `puzzles/fresh.py`):

| model | votes | seen | harder | unseen | objective |
|---|---|---|---|---|---|
| untrained model | 1 | 0.408 | 0.308 | 0.658 | 0.454 |
| 26,000 training puzzles | 5 | 0.600 | 0.617 | 0.679 | 0.636 |
| stage 1: 59,794 training puzzles | 5 | 0.688 | 0.729 | 0.692 | 0.701 |
| stage 1 + stage 2 (37,678 more rows) | 5 | 0.746 | 0.792 | 0.654 | 0.721 |
| the same model with the default voting | up to 12 | 0.758 | 0.804 | 0.671 | 0.735 |
| stage 1 + 2 + 3 (26,257 more rows), temperature 0.6 | up to 12 | 0.831 | 0.792 | 0.704 | 0.767 |
| **submitted: the same weights, temperature 0.8** | up to 12 | 0.844 | 0.783 | 0.729 | **0.778** |

Stage 2 gains on seen and harder puzzles and loses about 4 points on unseen types. It also trains on our own puzzles of the level used in the 'harder' set (never the same puzzles).

Stage 3 was compared with the stage 2 model at 5 votes on these 960 puzzles and on 480 new ones ('harder' puzzles and six more unseen types, `test3/` in the notebook output):

| test, 5 votes | model | seen | harder | unseen | objective |
|---|---|---|---|---|---|
| the 960 puzzles | stage 1 + 2 | 0.748 | 0.792 | 0.654 | 0.721 |
| the 960 puzzles | + stage 3 | 0.819 | 0.788 | 0.688 | 0.755 |
| same 'seen', new 'harder' and 'unseen' | stage 1 + 2 | 0.748 | 0.783 | 0.804 | 0.781 |
| same 'seen', new 'harder' and 'unseen' | + stage 3 | 0.819 | 0.771 | 0.788 | 0.792 |

The gain comes mainly from the seen families calendar (37 to 51 of 60) and coding (35 to 50 of 60). On the new 'harder' and 'unseen' puzzles stage 3 does not improve the score; the gain in the last pair is +0.011 with a 95% range of -0.017 to +0.033. The 960 puzzles were used to choose between models three times, and their errors guided the stage 3 data, so these scores are optimistic. Per-type counts: `results/comparison_stage3.txt`.

The sampling temperature was raised from 0.6 to 0.8 after a test on the 960 puzzles (0.767 to 0.778, 10 more correct). On the 480 newer puzzles, which were not used to pick this setting, 0.8 solved 394 and 0.6 solved 386. Both gains are small and could partly be luck. Details: `results/temperature_check.txt`.

All scores come from our own local puzzles, not from the hidden test. The experiments that led here:

First experiments: 8,000 training puzzles each, one answer per puzzle, 800 local test puzzles. 'Unseen' = 8 withheld puzzle types.

| run | strength | seen | harder | unseen | objective |
|---|---|---|---|---|---|
| untrained model | - | 0.404 | 0.275 | 0.472 | 0.383 |
| provided data only | 1.0 | 0.533 | 0.192 | 0.228 | 0.279 |
| + breadth | 1.0 | 0.475 | 0.488 | 0.200 | 0.339 |
| + breadth + own voice | 0.7 | 0.446 | 0.354 | 0.466 | 0.423 |
| + breadth + own voice | 1.0 | 0.454 | 0.458 | 0.425 | **0.444** |

Second experiments: 16,000 training puzzles, seat arithmetic written out.

| run | strength | votes | seen | harder | unseen | objective |
|---|---|---|---|---|---|---|
| 50% own voice | 1.0 | 1 | 0.454 | 0.542 | 0.419 | 0.464 |
| 50% own voice | 0.85 | 1 | 0.458 | 0.500 | 0.447 | 0.466 |
| 30% own voice | 1.0 | 1 | 0.500 | 0.558 | 0.438 | 0.490 |
| 30% own voice | 0.85 | 1 | 0.421 | 0.529 | 0.491 | 0.479 |
| 50% own voice | 1.0 | 5 | 0.479 | 0.583 | 0.525 | **0.527** |

Third step: 26,000 training puzzles, weekday and letter steps written out, up to 350 puzzles of each withheld type added.

| run | strength | votes | seen | harder | 'unseen' | objective |
|---|---|---|---|---|---|---|
| 26,000 puzzles | 1.0 | 5 | 0.567 | 0.654 | 0.731* | 0.655* |
| 26,000 puzzles | 0.85 | 5 | 0.554 | 0.625 | 0.700* | 0.631* |

\* Not a fair estimate for new puzzle types: this model was trained on other puzzles of these types. 'Seen' and 'harder' use puzzles that were never trained on.

## Submitted weights
- Download: https://www.kaggle.com/datasets/mythili24z341/novaminds-final-weights (version 1). Use its folder `weights/` as `--weights-dir`.
- Parameters: 1,720,574,976 (one merged model, no adapter)
- SHA-256 of `weights/base/model.safetensors`: `91dedd6a2d14d48f5787fcc0481fd83cac4458210289657eb95ba98e54591c6f`
- Check: 960 puzzles on one Kaggle T4 in 45 minutes at temperature 0.6, up to 12 samples per puzzle; official validator: VALID at 0.6 and at 0.8. The stage 2 model needed the same time for these and solved 2,000 puzzles in 63 minutes; the 2,000-puzzle rehearsal was not repeated for stage 3.

## Setup
1. On Kaggle, create a notebook with **GPU T4 x2** and Internet on.
2. Attach this repository (as a zip dataset), the organisers' starter kit and the model *Qwen 3 → transformers → 1.7b*.
3. Import a notebook from `notebooks/` and use *Save & Run All*. Each notebook says at the top which earlier output to attach. The notebooks install vLLM themselves.

`solve.py` needs no extra packages on the organisers' server and runs offline.

## Reproduce the weights
Run the notebooks in `notebooks/` in order on Kaggle (GPU T4 x2), with TEAM_SEED = 961739. They call:

```bash
python make_data.py --kit <starter kit> --seed 961739 --out data        # notebook 1
python self_solve.py ...                                                 # notebooks 1 and 3: the model's own solutions
python refresh.py --data data --seed 961739                              # notebook 3
python clarify.py --data data                                            # notebook 4
python mix.py --arm final --n 26000 --first data/wide_rows.jsonl --own-share 0.3 --out data/train_final.jsonl
python grow.py plan --kit <starter kit> --data data --seed 961739        # notebook 5: 33,794 more puzzles and the new test set
python self_solve.py --pool data/extra.jsonl ...                         # notebook 5: the model's own solutions
python grow.py build --data data                                         # notebook 5: data/train_big.jsonl
torchrun --nproc_per_node 2 train.py --model <Qwen3-1.7B> --train data/train_big.jsonl --out runs/big
python merge.py --model <Qwen3-1.7B> --adapter runs/big/adapter --strength 1.0 --out stage1
python polish.py --kit <starter kit> --data data --seed 961739 --tok <Qwen3-1.7B>     # notebook 6: data/train_polish.jsonl
torchrun --nproc_per_node 2 train.py --model stage1/base --train data/train_polish.jsonl --out runs/polish --lr 1e-4 --bs 1 --accum 16
python merge.py --model stage1/base --adapter runs/polish/adapter --strength 1.0 --out stage2
python stage3_data.py data/train_big.jsonl data/train_polish.jsonl       # notebook 8: data/train_stage3.jsonl and test3/
torchrun --nproc_per_node 2 train.py --model stage2/base --train data/train_stage3.jsonl --out runs/stage3 --lr 1e-4 --bs 1 --accum 16
python merge.py --model stage2/base --adapter runs/stage3/adapter --strength 1.0 --out weights
python solve.py --input test_inputs.jsonl --output-dir out/ --weights-dir weights/
```

The training files of stage 1 (`train_big.jsonl`) and stage 2 (`train_polish.jsonl`) are in the Kaggle dataset `mythili24z341/final-model-v3`, with the stage 2 weights that notebook 8 starts from (SHA-256 `d72496db...f0f00`). The stage 3 file `train_stage3.jsonl` is in the same dataset as the submitted weights. With these three files, only the `train.py` and `merge.py` commands are needed to retrain the submitted model. The stage 1 weights are in the Kaggle dataset `final-model-v2`; notebook 6 starts from them. Notebook 5 also uses our earlier 26,000-puzzle model (dataset `final-model`) for comparison. Training on GPUs in fp16 is not bit-for-bit repeatable, so hashes of a new run differ while the scores should agree closely.

## Compute
Kaggle, GPU T4 x2. Stage 1 took 203 minutes (59,794 examples), stage 2 took 220 minutes (37,678 examples) and stage 3 took 149 minutes (26,257 examples), each with 1 epoch and LoRA rank 32. Details are in `logs/` (stage 3), `logs/second_stage_notebook6/` and `logs/first_stage_notebook5/`. All experiments together took about 28 session hours (56 GPU hours).

## Files
| file | purpose |
|---|---|
| `puzzles/` | generators; `table.py` is the reasoning engine, `ours.py` holds extra types for this team |
| `make_data.py`, `mix.py`, `self_solve.py` | training and evaluation data |
| `refresh.py` | newer placement puzzles with the seat arithmetic written out |
| `clarify.py` | writes out weekday counting and letter pairs |
| `grow.py` | the larger training set and the new test set |
| `polish.py`, `explain.py` | stage 2 data: solutions that skip no step |
| `stage3_types.py`, `stage3_data.py` | stage 3 data: sums and dates written out in full, letter work, more types, and a new test set |
| `audit/` | separate programs that check every training answer from the puzzle text; `stage3_answers.py` does this for the stage 3 types |
| `train.py`, `merge.py` | LoRA training, merge with strength |
| `solve.py` | offline inference; `notebooks/7_final_check.ipynb` tests the stage 2 weights, the last cell of `notebooks/8_stage3.ipynb` the submitted ones (at temperature 0.6) |
| `experiment.py`, `errors.py` | result table and error analysis |
| `tests/` | independent checks of the puzzles and the pipeline |
| `logs/` | stage 3, the run that produced the submitted weights: configuration, loss and learning rate, hardware and GPU hours, weight hash (rebuilt from the printed Kaggle log, which is included) and its final test at temperature 0.6; subfolders hold stages 1 and 2 |
| `report.pdf` | technical report |
| `fresh/` | the 960 test puzzles with answers |
| `results/` | `official/` = answers and scores of the submitted model and setting (temperature 0.8); `temperature_0.6/` = the same weights at 0.6, with full generations; `temperature_check.txt` = the comparison; `comparison_stage3.txt` = stage 2 against stage 3 per type |
| `results_notebook6/` | answers and error analysis with 5 votes: `fresh_new` = stage 1 + stage 2, `fresh_old` = stage 1 |
| `results_notebook5/` | the same for notebook 5: `fresh_new` = stage 1, `fresh_old` = 26,000 puzzles, `fresh_untrained` = untrained model, 1 vote |

## Sources and tools
- Organisers' starter kit: data, `evaluate.py` (here `official_scorer.py`), `validate.py` (here `official_validator.py`), and the file layout and log format of `solve.py` and `train_sft.py`.
- Model: Qwen/Qwen3-1.7B. No other model produced training data.
- AI assistance: Claude (Anthropic) wrote the project code and drafted this README and the report. The team ran all training and evaluation on Kaggle.
