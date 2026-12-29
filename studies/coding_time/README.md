# Coding time with AI assistance

We reanalysed the 246 completed issues from the early-2025 METR study of 16 experienced open-source developers. The estimated time was 18.84% higher with AI access after adjusting for forecast unaided time and imputing missing post-review work using arm means. Using initial implementation time alone gave an adjusted estimate of 19.83% higher.

Removing one developer at a time left the sign positive throughout. The corresponding adjusted total-time estimates ranged from 15.09% to 24.49%. That range measures sensitivity to omitting a developer. The equal-developer-weight summary uses a different estimand and gives a 40.85% increase in total time. The outputs are [the pooled estimates](results/estimates.json) and [the robustness summary](results/robustness.json).

This is a reanalysis of an early-2025 sample and its specific tools. The paper's description of issues awaiting review and the blank post-review entries in the released CSV differ. The reproduction uses the pinned CSV as released and reports alternative assumptions about missing review time.

Download the CSV separately and run these commands from the repository root. Both scripts check the input checksum.

```sh
python3 studies/coding_time/replicate.py /path/to/data_complete.csv
python3 studies/coding_time/robustness.py /path/to/data_complete.csv
```

Source: Joel Becker, Nate Rush, Elizabeth Barnes and David Rein (2025), *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*, arXiv:2507.09089v2. The code and grouped outputs here are the lab's reanalysis. [Original paper](https://arxiv.org/abs/2507.09089v2) · [Pinned CSV](https://github.com/METR/Measuring-Early-2025-AI-on-Exp-OSS-Devs/blob/7ff2d7670235f531dff77eff58355bd77392f396/data_complete.csv)
