#!/bin/bash -l
#SBATCH --nodes=30
#SBATCH --ntasks-per-node=20
#SBATCH --time=24:00:00
#SBATCH --export=NONE
#SBATCH --exclusive 
#SBATCH --mail-user=venkatesh.pulletikurthi@fau.de
#SBATCH --mail-type=ALL
#SBATCH -e error_file_%j.e
#SBATCH -o logfile

source ~/.bash_profile
srun -n $SLURM_NTASKS ./nek5000 > logfile 2>&1

