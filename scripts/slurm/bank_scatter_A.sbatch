#!/bin/bash
#SBATCH -J gccap-bankscatter
#SBATCH -p kipac
#SBATCH -t 01:00:00
#SBATCH -c 2
#SBATCH --mem=32G
#SBATCH -o logs/bank_scatter_A_%j.out
set -e
cd /scratch/users/anaennis/gc-cap
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c
ml purge; ml system git/2.45.1 python/3.12.1 math py-pytorch/2.4.1_py312
echo "job $SLURM_JOB_ID node $(hostname) commit $(git rev-parse --short HEAD)"
#python3 scripts/checks/check_scores.py fiducial
#python3 scripts/checks/nonfinite_rows.py fiducial
PYTHONPATH="$PWD:$PYTHONPATH" python3 scripts/checks/bank_scatter_A.py fiducial results/scores/fiducial_superseded_51246207-16
