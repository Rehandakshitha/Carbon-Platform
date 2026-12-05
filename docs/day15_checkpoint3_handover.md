# DAY 15 - MONTE CARLO UNCERTAINTY AND SENSITIVITY

Project: Carbon Platform
Milestone: Checkpoint 3 - Model Prototype
Status: LOCAL SOFTWARE TESTING COMPLETE
Scientific approval: PENDING
Production readiness: NOT APPROVED

## 1. Objective

Develop a preliminary uncertainty-analysis system
for the Carbon Platform's tree biomass model.

Tasks:
- Monte Carlo uncertainty simulation
- Statistical uncertainty percentiles
- Illustrative conservative estimates
- Parameter sensitivity analysis
- Data quality scoring
- Unit testing and documentation

## 2. Monte Carlo Simulation

Module:
python/day15_monte_carlo.py

Existing model:
day12_site_adjusted_growth.py

Simulations: 1000
Parameters varied: 10
Random seed: 20261125

Sampling method:
Independent uniform distributions

All input distributions were synthetic.

Baseline biomass stock increase:
65.9444 kg CO2-equivalent

Simulated mean:
64.2186 kg CO2-equivalent

Minimum:
30.6401 kg CO2-equivalent

Maximum:
124.0264 kg CO2-equivalent

Results represent hypothetical changes
in living-biomass carbon stock before losses.

## 3. Uncertainty Percentiles

Module:
python/day15_uncertainty_intervals.py

Results:

P5: 41.1330 kg CO2e
Median: 62.6383 kg CO2e
P95: 91.6274 kg CO2e

These percentiles describe the distribution
of synthetic model outcomes.

They are not validated confidence intervals.

## 4. Conservative Scenario

Module:
python/day15_conservative_estimate.py

Illustrative P5:
41.1330 kg CO2e

Synthetic fixed losses:
Mortality: 5 kg CO2e
Pruning: 4 kg CO2e
Harvest: 8 kg CO2e
Fire: 2 kg CO2e

Total losses: 19 kg CO2e

P5 minus fixed losses:
22.1330 kg CO2e

This is an illustrative living-biomass
stock-change scenario.

Loss uncertainty was not simulated.

The result is NOT verified net
atmospheric CO2 removal.

## 5. Sensitivity Analysis

Module:
python/day15_parameter_sensitivity.py

Methods:
- One-at-a-time sensitivity
- Spearman rank correlation

Top OAT output swings:

1. Growth rate: 31.4013 kg CO2e
2. Water: 23.2745 kg CO2e
3. Stress: 18.3179 kg CO2e

Top Spearman correlations:

1. Growth rate: 0.5930
2. Water: 0.4358
3. Stress: 0.3285

These rankings depend on the
synthetic parameter distributions.

No Sobol variance decomposition
was performed.

## 6. Data Quality Scoring

Module:
python/day15_data_quality_score.py

Provisional quality rubric: 0-100

Maximum component points:

Model tier: 20
Sensor coverage: 25
Measurement freshness: 20
Gap filling: 15
Parameter approval: 20

Synthetic demonstration score:
10/100

Validated quality score:
NOT AVAILABLE

The 10/100 result is not a measured
accuracy score for the Carbon Platform.

Missing supporting evidence receives
zero points under the proposed rubric.

The scoring weights require scientific
and stakeholder review.

## 7. Unit Testing

Monte Carlo: 11 passed
Uncertainty intervals: 13 passed
Conservative scenario: 15 passed
Sensitivity analysis: 15 passed
Data quality scoring: 20 passed

TOTAL: 74
PASSED: 74
FAILED: 0

Test command:

python -m unittest discover -s python -p "day15_test_*.py" -v

## 8. Scientific Limitations

- Species-specific parameters are unapproved.
- Sampling distributions are hypothetical.
- Input correlations are not represented.
- Wood density is not sampled in the
  current growth-based Monte Carlo model.
- Loss uncertainty is not propagated.
- Site-specific scientific calibration
  is outstanding.
- No independent field validation occurred.
- Carbon pool accounting remains incomplete.
- Results are not verified annual
  atmospheric CO2 removal.

## 9. Outstanding Requirements

- Obtain approved growth parameters.
- Source empirical parameter uncertainty.
- Model correlations among uncertain inputs.
- Integrate wood-density uncertainty
  where supported by allometry.
- Propagate mortality and harvest uncertainty.
- Perform stronger global sensitivity analysis.
- Validate predictions against field data.
- Review the data quality scoring rubric.
- Obtain scientific and mentor approval.
- Integrate validated models into production.

## 10. Checkpoint 3 Conclusion

Day 15 local development achieved:

- 1000 Monte Carlo simulations
- P5, median and P95 calculations
- Illustrative lower-percentile scenario
- Two parameter sensitivity methods
- Sensitivity visualizations
- Provisional 0-100 data quality scoring
- 74 passing unit tests

Checkpoint 3 mathematical and software
prototype is complete.

Scientific calibration, validation and
production acceptance remain pending.
