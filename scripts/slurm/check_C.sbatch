#!/bin/bash
#SBATCH -J gccap-checkC
#SBATCH -p kipac
#SBATCH -t 01:00:00
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -o logs/check_C_%j.out
set -e
cd /scratch/users/anaennis/gc-cap
echo "2e50e070598483057f07ee1f2a79bdc780be0324f331cd862f073311285fae11  CRITERIA.md" | sha256sum -c
ml purge; ml system git/2.45.1 python/3.12.1 math py-pytorch/2.4.1_py312
echo "job $SLURM_JOB_ID node $(hostname) commit $(git rev-parse --short HEAD)"
python3 -c "
import numpy as np,glob,collections
d=np.load('results/test_sub/fiducial.npz'); cls=d['cls'] if 'cls' in d.files else d['label']; b=d['bin']
for k in ('C_bank1','C_bank2'):
    s=np.concatenate([np.load(f)['score'] for f in sorted(glob.glob(f'results/scores/fiducial/{k}/*.npz'))])
    n=s.size; c,bb=cls[:n],b[:n]; bad=~np.isfinite(s)
    print(k,'rows',n,'test rows',cls.size,'nan',np.isnan(s).sum(),'+inf',np.isposinf(s).sum(),'-inf',np.isneginf(s).sum())
    for key,v in sorted(collections.Counter(zip(c[bad].tolist(),bb[bad].tolist())).items()): print('  cls,bin',key,v,'of',int(((c==key[0])&(bb==key[1])).sum()))
"
python3 scripts/checks/regress_C.py fiducial results/scores/fiducial_superseded_51246207-16
