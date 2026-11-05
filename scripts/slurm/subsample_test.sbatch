#!/bin/bash
#SBATCH --job-name=gccap-sub
#SBATCH --partition=kipac
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --output=logs/subsample_test_%A_%a.out
# Subsample test-set GCs to quota (author decision 2026-11-05). One config per array task. Restartable.
# Usage: sbatch --array=0-16 scripts/slurm/subsample_test.sbatch
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
CONFIG_IDS=(fiducial lib_padova feh_wide pz_alt ratio_10 ratio_100 depth_m1.0 depth_m0.5 depth_p0.5 depth_p1.0
            depth_C10 slope_0.25 corner_a corner_b corner_c arm_S paper_depth)
CID=${CONFIG_IDS[$SLURM_ARRAY_TASK_ID]}
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c -
DIRTY=$(git status --porcelain gccap scripts | wc -l)
echo "job=${SLURM_ARRAY_JOB_ID}_$SLURM_ARRAY_TASK_ID node=$(hostname) commit=$(git rev-parse HEAD) dirty=$DIRTY config=$CID date=$(date -Is)"
[ "$DIRTY" = 0 ] || { echo "uncommitted changes in gccap/scripts; refusing"; exit 1; }
ml purge; ml system git/2.45.1 python/3.12.1 math py-pytorch/2.4.1_py312
export PYTHONPATH="$PWD"
.venv/bin/python scripts/subsample_test.py "$CID"
echo "$(date -Is) subsample_test job ${SLURM_ARRAY_JOB_ID}_$SLURM_ARRAY_TASK_ID ($CID) on $(hostname): done (see logs/subsample_test_${SLURM_ARRAY_JOB_ID}_$SLURM_ARRAY_TASK_ID.out)" >> RUN_LOG.md
