#!/bin/bash -l
#SBATCH --nodes=30
#SBATCH --ntasks-per-node=72
#SBATCH --time=24:00:00
#SBATCH --export=NONE
#SBATCH --exclusive 
#SBATCH --mail-user=venkatesh.pulletikurthi@fau.de
#SBATCH --mail-type=ALL
#SBATCH -e error_file_%j.e
#SBATCH -o logfile

source ~/.bash_profile

module unload intel
module load openmpi/4.1.2-intel2021.4.0
###########################################################
casename='case1PRfnd'
echo $casename > SESSION.NAME
echo `pwd`'/' >> SESSION.NAME

###########################################################
last_dir='../'

#choose your restart file
export this_f="1"

#if [[ "$this_f" == "1" ]];then
#  printf '%s\n' "first file"
#  printf '%s\n' "$this_f"
#  cp $last_dir/rs6restart10.f00001 ./rs6restart10.f00004 &
#  cp $last_dir/rs6restart10.f00002 ./rs6restart10.f00005 &
#  cp $last_dir/rs6restart10.f00003 ./rs6restart10.f00006 &
#else
#  if [[ "$this_f" == "2" ]];then
#    printf '%s\n' "second file"
#    printf '%s\n' "$this_f"
#    cp $last_dir/rs6restart10.f00004 ./rs6restart10.f00004 &
#    cp $last_dir/rs6restart10.f00005 ./rs6restart10.f00005 &
#    cp $last_dir/rs6restart10.f00006 ./rs6restart10.f00006 &
#  fi
#fi

srun -n $SLURM_NTASKS ./nek5000 > logfile 2>&1

