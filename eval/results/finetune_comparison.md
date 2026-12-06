# Fine-tuning comparison: base vs LoRA scorer

Test set: 50 held-out scoring examples (split by idea, so no idea appears in both train and test). Run on a Colab T4 GPU on 2026-12-06.

| model | n | MAE ↓ | within 1 point ↑ | valid JSON ↑ | real evidence ids ↑ | latency (ms) | cost / score |
|---|---|---|---|---|---|---|---|
| base Qwen2.5-1.5B-Instruct | 50 | 1.612 | 0.22 | 1.00 | 0.363 | 5102 | $0 |
| fine-tuned (LoRA r16) | 50 | 0.189 | 0.70 | 0.98 | 0.98 | 6333 | $0 |

How to read the metrics:
- MAE is averaged only over rows where a numeric comparison is possible (both gave a score, or both abstained). Within 1 point is divided by all 50 rows, so a wrong abstain/score decision or an invalid reply counts as a miss. About 15 rows still fail on whether to abstain, not on the score value.
- Real evidence ids = share of cited ids that exist in the EVIDENCE block (0.36 -> 0.98). The Verdict Engine discards scores with fake citations, so this is the biggest practical gain.
- Valid JSON fell by one reply in 50. Latency rose about 24% because the adapter was not merged for this run.
- The hosted-model row was not run (no paid API credit).

Training: Qwen2.5-1.5B-Instruct, LoRA r=16, alpha=32, dropout 0.05, lr 2e-4, 3 epochs, batch 2 x grad-accum 8, max length 2048, seed 42; 275 train / 56 test; labels drafted by Qwen2.5-3B-Instruct, 60 hand-checked. Train time 12.7 min.

Limitations:
- Overfitting: test loss rose every epoch (0.582 -> 0.702 -> 0.779) while train loss stayed about 0.03. Epoch 1 was the best checkpoint; next run should use 1 epoch or early stopping.
- Most labels come from the 3B drafter, so part of the gain is imitation of the drafter. 50 test rows is a small sample.
- Did not help: competition score for "Edgerun" - human 0.0, fine-tuned 2.0; the human label's own reason says the evidence is silent on competitors, so it should have been an abstain.
