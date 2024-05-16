export hostname=`echo $HOSTNAME | sed s/-/./`
export PS1="\[\033[36m\]\u\[\033[m\]@\[\033[32m\]\h:\[\033[33;1m\]\w\[\033[m\]\$ "
export CLICOLOR=1
export LSCOLORS=ExFxBxDxCxegedabagacad
alias ls='ll -lrth'
alias sublime='$WORK/sublime/opt/sublime_text/sublime_text'

module purge
module load intel/2022.1.0
module load openmpi/4.1.3-intel2022.1.0
module load netcdf-fortran/4.5.3-intel-impi
module load python
module load cmake/3.23.1


export PATH=$HOME/KTH_Framework/Nek5000/bin:$PATH
#export NEK_SOURCE_ROOT=$HOME/KTH_Framework/Nek5000

## Bash local
if [ -f ${HOME}/.bash_local ]; then
    source ${HOME}/.bash_local
fi



# .bash_profile

# Get the aliases and functions
if [ -f ~/.bashrc ]; then
	. ~/.bashrc
fi
