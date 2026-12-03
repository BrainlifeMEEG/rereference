# Copyright (c) 2020 brainlife.io
#
# This file is the main script for re-referencing MEG/EEG Epochs files.
#
# Author: Kamilya Salibayeva
# Indiana University

# set up environment
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'brainlife_utils'))

import numpy as np
import mne

from brainlife_utils import (
    load_config,
    setup_matplotlib_backend,
    ensure_output_dirs,
    create_product_json,
    add_info_to_product,
    require_config_keys,
)

# Set up matplotlib for headless execution
setup_matplotlib_backend()

# Load configuration
config = load_config()
require_config_keys(config, ['epochs', 'ref_ch'])

fname = config['epochs']
ref_ch = config['ref_ch']


def exit_with_error(message):
    """Write an error message to product.json and exit cleanly."""
    product_items = []
    add_info_to_product(product_items, message, 'error')
    create_product_json(product_items)
    sys.exit(1)


# Validate ref_ch: 'average', 'REST', a channel name, a comma-separated string of
# channel names ('Cz, Pz'), or a list of channel names
invalid_ref_ch = (
    f"Invalid ref_ch value: {ref_ch!r}. Must be 'average', 'REST', a channel name, "
    "a comma-separated string of channel names or a list of channel names."
)
if isinstance(ref_ch, str):
    ref_ch = ref_ch.strip()
    if ref_ch not in ('average', 'REST'):
        ref_ch = [ch.strip() for ch in ref_ch.split(',') if ch.strip()]
        if not ref_ch:
            exit_with_error(invalid_ref_ch)
elif not (isinstance(ref_ch, list) and all(isinstance(ch, str) and ch for ch in ref_ch)):
    exit_with_error(invalid_ref_ch)

ensure_output_dirs('out_dir')

epochs = mne.read_epochs(fname)

# Channel-name references: every requested channel must exist in the data
if isinstance(ref_ch, list):
    missing = [ch for ch in ref_ch if ch not in epochs.ch_names]
    if missing:
        exit_with_error(f"Reference channel(s) not found in the epochs: {', '.join(missing)}")

forward = None
if ref_ch == 'REST':
    # REST needs a forward model built from the electrode positions of the data
    # itself: sphere conductor model + volume source space + forward solution.
    eeg_picks = mne.pick_types(epochs.info, meg=False, eeg=True, exclude='bads')
    no_position = [
        epochs.ch_names[i] for i in eeg_picks
        if not np.all(np.isfinite(epochs.info['chs'][i]['loc'][:3]))
        or not np.any(epochs.info['chs'][i]['loc'][:3])
    ]
    if len(eeg_picks) == 0 or no_position:
        exit_with_error(
            "ref_ch='REST' needs EEG channels with electrode positions (a montage or "
            "digitization) in the epochs; "
            + ("no EEG channels were found." if len(eeg_picks) == 0
               else f"no position for: {', '.join(no_position)}.")
        )
    try:
        sphere = mne.make_sphere_model('auto', 'auto', epochs.info)
        src = mne.setup_volume_source_space(sphere=sphere, exclude=30., pos=15.)
        forward = mne.make_forward_solution(epochs.info, trans=None, src=src, bem=sphere)
    except Exception as err:
        exit_with_error(
            "ref_ch='REST' could not build a forward model from the electrode "
            f"positions of the epochs: {err}"
        )

epochs.set_eeg_reference(ref_channels=ref_ch, forward=forward)

# save mne/epochs
epochs.save(os.path.join('out_dir', 'meg-epo.fif'))

# == CREATE PRODUCT.JSON ==
product_items = []
add_info_to_product(product_items, f"Re-referenced epochs using: {ref_ch}", 'success')
create_product_json(product_items)
