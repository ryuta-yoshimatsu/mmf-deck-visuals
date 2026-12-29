# MMF deck visuals

Charts for the Many Model Forecasting pitch deck. All data is synthetic and generated in `make_charts.py` with a fixed seed.

```bash
uv venv && uv pip install matplotlib numpy
python make_charts.py   # writes PNGs to img/
```

| File | Slide | Message |
|---|---|---|
| A_no_silver_bullet | No silver bullet | A different model wins on each type of series |
| B_wall_of_series | Why it is hard | Many series, many patterns |
| C_backtest | Champion per series | Rolling backtest picks the winner |
| D_winner_changes | Winner changes | The best model shifts over time |
| E_share_of_wins | 55 models | No single model wins most series |
| F_intervals_hierarchy | Forecasts planners can act on | Calibrated ranges and coherent hierarchy |
| G_accuracy_gap | Accuracy | Champion per series vs one model for all (illustrative) |
| H_coverage | Calibrated intervals | Coverage before and after conformal calibration |

Font: DM Sans (SIL Open Font License), from Google Fonts.
