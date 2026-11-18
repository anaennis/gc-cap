#!/bin/bash
#SBATCH --job-name=gccap-diagA
#SBATCH --partition=owners
#SBATCH -G 1
#SBATCH -C "GPU_SKU:A100_SXM4|GPU_SKU:A100_PCIE"
#SBATCH --time=08:00:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=96G
#SBATCH --output=logs/diag_A_%j.out
# Diagnose Set A regression mismatches (scripts/checks/diag_A.py).
# Usage: sbatch scripts/slurm/diag_A.sbatch CID OLD_DIR {1|2}
set -euo pipefail
cd "$SLURM_SUBMIT_DIR"
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c -
DIRTY=$(git status --porcelain gccap scripts | wc -l)
echo "job=$SLURM_JOB_ID restart=${SLURM_RESTART_COUNT:-0} node=$(hostname) commit=$(git rev-parse HEAD) dirty=$DIRTY args=$* date=$(date -Is)"
[ "$DIRTY" = 0 ] || { echo "uncommitted changes in gccap/scripts; refusing"; exit 1; }
ml purge; ml system git/2.45.1 python/3.12.1 math py-pytorch/2.4.1_py312
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export PYTHONPATH="$PWD"
.venv/bin/python scripts/checks/diag_A.py "$@"
echo "$(date -Is) diag_A job $SLURM_JOB_ID ($*) on $(hostname): done (see logs/diag_A_$SLURM_JOB_ID.out)" >> RUN_LOG.md
