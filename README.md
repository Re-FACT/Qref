# Quality of Result Extraction Framework (Qref) for eFPGA netlists <img src="./docs/source/appendix/qref_logo_small_compressed.png" width="400" align="right">

[![Test](https://github.com/Re-FACT/Qref/actions/workflows/test.yml/badge.svg)](https://github.com/Re-FACT/Qref/actions/workflows/test.yml)
[![Code Format](https://github.com/Re-FACT/Qref/actions/workflows/format.yaml/badge.svg)](https://github.com/Re-FACT/Qref/actions/workflows/format.yaml)

Version: see [`VERSION.md`](VERSION.md)

Qref is a python-based general-purpose eFPGA *Quality-of-Result* (QoR) extraction framework.
Qref is to solve a fundemental problem: timing and power extraction methodology for eFPGAs is different than ASICs.

- eFPGA netlists consist of repeatable tiles and subblocks, being highly hierachical
- eFPGA does not have a specific critical path but all the paths should be treated equivalently

Therefore, timing and power extraction should be performed in a hierachical way so that uniform timing can be ensured for all the tiles and subblocks.

Qref is the one-stop solution to run STA tasks for a complete eFPGA fabric hierarchically and report the result in tables and diagrams, which is easy for developers to analyze

Qref supports both commercial and open-source simulators

- OpenSTA
- Synopsys PrimeTime

![TimingHistogram](docs/source/manual/file_formats/clb_xbar_dist.png)
![PowerDistribution](docs/source/manual/file_formats/power_dist.png)
![PowerHistogram](docs/source/manual/file_formats/power_histo.png)

## Documentation

Full documentatation can be found [here](https://qref.readthedocs.io/en/latest/)

## Developer Guidelines

Please read the [contributor_guidelines](https://qref.readthedocs.io/en/latest/developer/contributor_guidelines/) if you would like to contribute to the project.
