#!/bin/bash
#SBATCH --job-name=gccap-test
#SBATCH --partition=kipac
#SBATCH --time=24:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=96G
#SBATCH --output=logs/build_test_%A_%a.out
# Production test sets, one configuration per array task (index into CONFIG_IDS). Restartable per config.
# Usage: sbatch --array=0-16 scripts/slurm/build_test.sbatch [--smoke]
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
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export PYTHONPATH="$PWD"
.venv/bin/python scripts/build_test.py "$CID" "$@"
echo "$(date -Is) build_test job ${SLURM_ARRAY_JOB_ID}_$SLURM_ARRAY_TASK_ID ($CID $*) on $(hostname): done (see logs/build_test_${SLURM_ARRAY_JOB_ID}_$SLURM_ARRAY_TASK_ID.out)" >> RUN_LOG.md
