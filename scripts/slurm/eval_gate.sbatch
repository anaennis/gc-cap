#!/bin/bash
#SBATCH --job-name=gccap-gate
#SBATCH --partition=kipac
#SBATCH --time=02:00:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=32G
#SBATCH --output=logs/eval_gate_%j.out
# Bound validity gate for one config (scripts/eval_gate.py). Exit 3 = gate FAILED (STOP, CRITERIA §7).
# Usage: sbatch scripts/slurm/eval_gate.sbatch CID
set -uo pipefail
cd "$SLURM_SUBMIT_DIR"
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c - || exit 1
DIRTY=$(git status --porcelain gccap scripts | wc -l)
echo "job=$SLURM_JOB_ID node=$(hostname) commit=$(git rev-parse HEAD) dirty=$DIRTY args=$* date=$(date -Is)"
[ "$DIRTY" = 0 ] || { echo "uncommitted changes in gccap/scripts; refusing"; exit 1; }
ml purge; ml system git/2.45.1 python/3.12.1 math
export PYTHONPATH="$PWD"
.venv/bin/python scripts/eval_gate.py "$1"; rc=$?
echo "$(date -Is) eval_gate job $SLURM_JOB_ID ($1) on $(hostname): exit $rc (see logs/eval_gate_$SLURM_JOB_ID.out)" >> RUN_LOG.md
exit $rc
