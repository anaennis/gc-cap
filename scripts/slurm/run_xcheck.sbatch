#!/bin/bash
#SBATCH --job-name=gccap-xcheck
#SBATCH --partition=kipac
#SBATCH --time=2-00:00:00
#SBATCH --cpus-per-task=16
#SBATCH --mem=180G
#SBATCH --output=logs/run_xcheck_%x_%j.out
# GBDT cross-check models for one (config, N_GC) on CPU (scripts/run_xcheck.py). Restartable per feature set.
# Usage: sbatch -J xcheck-CID-N scripts/slurm/run_xcheck.sbatch CID N_GC [--smoke]
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c -
DIRTY=$(git status --porcelain gccap scripts | wc -l)
echo "job=$SLURM_JOB_ID restart=${SLURM_RESTART_COUNT:-0} node=$(hostname) commit=$(git rev-parse HEAD) dirty=$DIRTY args=$* date=$(date -Is)"
[ "$DIRTY" = 0 ] || { echo "uncommitted changes in gccap/scripts; refusing"; exit 1; }
lscpu | grep -E "Model name|^CPU\(s\)"
ml purge; ml system git/2.45.1 python/3.12.1 math
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export PYTHONPATH="$PWD"
.venv/bin/python scripts/run_xcheck.py "$1" "$2" "$SLURM_CPUS_PER_TASK" "${@:3}"
echo "$(date -Is) run_xcheck job $SLURM_JOB_ID ($*) on $(hostname): done (see logs/run_xcheck_${SLURM_JOB_NAME}_$SLURM_JOB_ID.out)" >> RUN_LOG.md
