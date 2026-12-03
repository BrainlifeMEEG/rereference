<h1 align="center">Set EEG reference</h1>

<p align="center">
  Re-references epoched EEG data to the average reference or to chosen channels with MNE-Python set_eeg_reference.
</p>

<p align="center">
  <a href="https://github.com/brainlife/abcd-spec"><img src="https://img.shields.io/badge/ABCD_Spec-v1.1-green.svg" alt="ABCD Spec v1.1"></a>
  <a href="https://doi.org/10.25663/brainlife.app.745"><img src="https://img.shields.io/badge/Brainlife-brainlife.app.745-blue.svg" alt="Run on brainlife.io"></a>
  <a href="license.txt"><img src="https://img.shields.io/badge/License-AGPL--3.0-lightgrey.svg" alt="License"></a>
</p>

## At a glance

<!-- brainlife-app:begin (generated from the App manifest; edit the manifest, not this block) -->

> **Re-references epoched EEG data to the average reference or to chosen channels with MNE-Python set_eeg_reference.**

Reads MNE epochs, calls `epochs.set_eeg_reference` with the chosen reference and saves the re-referenced epochs; a `product.json` message records the reference that was applied. Use it during EEG preprocessing when the recording reference is not the one wanted for analysis. `ref_ch` is `"average"` (average of all EEG channels), `"REST"` (Reference Electrode Standardization Technique, which needs electrode positions in the epochs), or one or more channel names given as a list or as a comma-separated string such as `"Cz, Pz"`.

| | |
|---|---|
| **Inputs** | `neuro/meeg/mne/epochs` |
| **Outputs** | `neuro/meeg/mne/epochs` |
| **Container** | `brainlifemeeg/mne:1.12.1` |
| **Resources** | 1 CPU · 10 GB memory · 0.25 h walltime |
| **Run it** | [doi.org/10.25663/brainlife.app.745](https://doi.org/10.25663/brainlife.app.745) |

#### Inputs

| Input | Datatype | Required | Description |
|---|---|---|---|
| `epochs` | `neuro/meeg/mne/epochs` | yes | Epoched EEG data to re-reference (MNE `-epo.fif`). |

#### Outputs

| Output | Datatype | Description |
|---|---|---|
| `out_dir` | `neuro/meeg/mne/epochs` | Re-referenced epochs (`meg-epo.fif`). |

<details>
<summary><b>Parameters</b> (1)</summary>

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ref_ch` | string \| list | `required` | Reference scheme: `"average"` for the average of all EEG channels, `"REST"` for the Reference Electrode Standardization Technique (needs EEG electrode positions in the epochs), or the channel(s) to use as the new reference, as a list or a comma-separated string (`"Cz, Pz"`). |

</details>

<!-- brainlife-app:end -->

## Running the App

### On brainlife.io

Open the App at [doi.org/10.25663/brainlife.app.745](https://doi.org/10.25663/brainlife.app.745), select your epoched data (`neuro/meeg/mne/epochs`) as the `epochs` input, set `ref_ch` and press **Execute**. The re-referenced epochs are saved to your project as `neuro/meeg/mne/epochs`.

### Locally

You need [Singularity/Apptainer](https://apptainer.org/) (the App runs in `brainlifemeeg/mne:1.12.1`).

1. Clone this repository with its submodule:

   ```bash
   git clone --recurse-submodules --branch v1.0 https://github.com/BrainlifeMEEG/rereference.git
   cd rereference
   ```

2. Create `config.json` with the path to your input and the parameters:

   ```json
   {
       "epochs": "/path/to/sub-01_task-example_epo.fif",
       "ref_ch": "average"
   }
   ```

3. Run `./main`.

## Configuration Parameters

| key | type | default | description |
|---|---|---|---|
| `ref_ch` | string \| list | `required` | Reference scheme: `"average"` for the average of all EEG channels, `"REST"` for the Reference Electrode Standardization Technique, or the channel(s) to use as the new reference, as a list (for example `["TP9", "TP10"]`) or as a comma-separated string (`"TP9, TP10"`; a single name such as `"Cz"` works too). Channel names must exist in the epochs. A missing or blank value, or a channel name that is not in the epochs, stops the App with an error message in `product.json`. |

## Local Testing

In an environment that already has MNE-Python installed, run the script directly from the app directory, with `config.json` set to your epochs path and the desired `ref_ch`:

```bash
python3 main.py
```

## Technical Details

- `main.py` reads `epochs` and `ref_ch` from `config.json`; both are required.
- `ref_ch` is checked before use: it must be `"average"`, `"REST"`, a non-empty string of channel names (split on commas, spaces around names are stripped) or a list of channel names, otherwise the App writes an error message to `product.json` and exits. Channel names that are not in the epochs also stop the App with an error message.
- The epochs are read with `mne.read_epochs`, re-referenced with `epochs.set_eeg_reference` and saved to `out_dir/meg-epo.fif`.
- For `ref_ch: "REST"`, the App builds the forward model REST requires from the epochs' own `info`: a sphere conductor model (`mne.make_sphere_model("auto", "auto", info)`), a volume source space (`mne.setup_volume_source_space(sphere=sphere, exclude=30., pos=15.)`) and a forward solution (`mne.make_forward_solution(info, trans=None, src=src, bem=sphere)`), then calls `set_eeg_reference("REST", forward=forward)`. The sphere is fitted to the electrode positions, so every good EEG channel needs a position (a montage or digitization stored in the epochs).
- No figures and no HTML report are produced; `product.json` holds a single message naming the reference that was applied.

## Limitations

- `ref_ch: "REST"` needs EEG channels with electrode positions in the epochs. If the epochs have no EEG channels, or some good EEG channel has no position, the App stops with an explanatory message in `product.json`; add a montage to the epochs (for example with `epochs.set_montage`) before running the App. The REST forward model is a spherical head model, not an individual head model.
- A channel-name reference is applied as the plain mean of the named channels; the App does not check whether a named channel is marked bad.

## Citing

If you use this App, please cite it, the software it builds on and brainlife.io:

- Set EEG reference. brainlife.io App. [doi:10.25663/brainlife.app.745](https://doi.org/10.25663/brainlife.app.745)
- Gramfort A, et al. MEG and EEG data analysis with MNE-Python. Front Neurosci 7(267):1-13 (2013). [doi:10.3389/fnins.2013.00267](https://doi.org/10.3389/fnins.2013.00267)
- Hayashi S, Caron BA, Heinsfeld AS, et al. brainlife.io: a decentralized and open-source cloud platform to support neuroscience research. *Nature Methods* 21:809–813 (2024). [doi:10.1038/s41592-024-02237-2](https://doi.org/10.1038/s41592-024-02237-2)
- Avesani P, McPherson B, Hayashi S, et al. The open diffusion data derivatives, brain data upcycling via integrated publishing of derivatives and reproducible open cloud services. *Scientific Data* 6:69 (2019). [doi:10.1038/s41597-019-0073-y](https://doi.org/10.1038/s41597-019-0073-y)

## Authors

- Kamilya Salibayeva (https://github.com/KSalibay)

## Funding

[![Wellcome-226486/Z/22/Z](https://img.shields.io/badge/Wellcome-226486%2FZ%2F22%2FZ-purple.svg)](https://wellcome.org/)
[![NIH-NINDS-U24NS140384](https://img.shields.io/badge/NIH_NINDS-U24NS140384-green.svg)](https://reporter.nih.gov/project-details/11261037)
[![NIH-NINDS-UM1NS132207](https://img.shields.io/badge/NIH_NINDS-UM1NS132207-green.svg)](https://reporter.nih.gov/project-details/11411328)
[![NIH-NIBIB-R01EB029272](https://img.shields.io/badge/NIH_NIBIB-R01EB029272-green.svg)](https://reporter.nih.gov/project-details/10262925)
[![NIH-NIBIB-R01EB030896](https://img.shields.io/badge/NIH_NIBIB-R01EB030896-green.svg)](https://reporter.nih.gov/project-details/10428625)
[![NIH-NIMH-R01MH126699](https://img.shields.io/badge/NIH_NIMH-R01MH126699-green.svg)](https://reporter.nih.gov/project-details/10460628)
[![NIH-NIDCD-R01DC020088](https://img.shields.io/badge/NIH_NIDCD-R01DC020088-green.svg)](https://reporter.nih.gov/project-details/11140284)
[![NSF-BCS-1734853](https://img.shields.io/badge/NSF_BCS-1734853-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1734853)
[![NSF-BCS-2203524](https://img.shields.io/badge/NSF_BCS-2203524-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2203524)
[![NSF-IIS-1636893](https://img.shields.io/badge/NSF_IIS-1636893-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1636893)
[![NSF-OAC-2148729](https://img.shields.io/badge/NSF_OAC-2148729-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148729)
[![NSF-IIS-1912270](https://img.shields.io/badge/NSF_IIS-1912270-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1912270)
[![NSF-IIS-2148700](https://img.shields.io/badge/NSF_IIS-2148700-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148700)
[![NSF-OAC-1916518](https://img.shields.io/badge/NSF_OAC-1916518-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1916518)
[![ANR-20-NEUC-0004](https://img.shields.io/badge/ANR-20--NEUC--0004-orange.svg)](https://anr.fr/Project-ANR-20-NEUC-0004/)

<sub>brainlife.io, which runs this App, is publicly funded by Wellcome, the U.S. National Institutes of Health and the U.S. National Science Foundation; acknowledging that support helps keep it running. These Apps were also supported by the French Agence Nationale de la Recherche (ANR-20-NEUC-0004).</sub>

## License

Copyright (c) 2026 MEEG Brainlife team. Licensed under AGPL-3.0, see [license.txt](license.txt).
