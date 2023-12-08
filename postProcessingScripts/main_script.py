###########################################################
# Post-processing of the 2D statistics
###########################################################
# Based on 
# Saleh Rezaeiravesh, salehr@kth.se
# Daniele Massaro, dmassaro@kth.se
# scripts from KTH Framework expanded to square pillars in a
# channel by Venkatesh Pulletikurthi
#----------------------------------------------------------


# This script requires int_fld1, int_fld2, int_fld3..... for uncertaininty quantification 
# and int_fldSpec which is the stat average interpolated by taking all the available sts files.

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
sys.path.append("./modules/")
from reader_int_fld import read_int_fld
from pymech.neksuite import readnek
from scipy import stats
from pdb import set_trace
import auxillaryFunctions as AF
import matplotlib as mpl
from matplotlib.ticker import FuncFormatter, MultipleLocator
from _interface import dbMaker,read_pp_inputs
import turbStats as tstats
import plotter

mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['font.family'] = 'STIXGeneral'
DPI = 400


# Set the path to the directory at which `int_fld` files are located
data_path="/home/woody/iwst/iwst087h/cases/simpChann/restart1/simpChannStatsEvaltd/"
plot_path="/home/woody/iwst/iwst087h/cases/simpChann/restart1/simpChannStatsEvaltd/plots/"

#data_path="/home/woody/iwst/iwst087h/cases/checkrough3DCorr/restart1/postProcWorking/"
#plot_path="/home/woody/iwst/iwst087h/cases/checkrough3DCorr/restart1/postProcWorking/plots/"

if not os.path.exists(plot_path):
    os.makedirs(plot_path)


Tsamp = 14	# Enter the number of int_fld files
TsrsNf  = 39
SpSamp  = 8 # Enter the spatial periodicity number, in the square pillars case, it will be number of pillars
Nloc=1 #number of individual spatial locations
Nsamp = Tsamp*SpSamp # sampling size would be number of int_fld files (time stamp files) and spatial periodicity


cfdnc = 0.95 #confidence interval for the UQ

UQEval = True #True for evaluation of uncertainity quantification
Tsrs = True #True for time series which includes premultiplied energy spectra

inputParams = AF.inputsUQ(data_path,Tsamp,SpSamp,Nloc,Nsamp,cfdnc)

#Code 

if UQEval:
	MeanVar = AF.UQEval(inputParams)
	for xloc in range(Nloc):
	#Ulog
		utau = np.sqrt(np.abs(MeanVar['profsMean']['nu']*MeanVar['profsMean']['dUdy'][xloc,0]))
		utauVar = np.sqrt(MeanVar['profsVar']['nu']*MeanVar['profsVar']['dUdy'][xloc,0])

		Umax = np.max(MeanVar['profsMean']['U'][xloc])


		Ubar = MeanVar['profsMean']['U'][xloc]
		UbarVar = MeanVar['profsVar']['U'][xloc]
		Lowlim = (Ubar-MeanVar['tfac']*np.sqrt(UbarVar/Nsamp))/(utau)
		Uplim = (Ubar+MeanVar['tfac']*np.sqrt(UbarVar/Nsamp))/(utau)

		yplus = MeanVar['profsMean']['y'][xloc]*utau/MeanVar['profsMean']['nu']

		plotinpts = AF.inputsPlot(plot_path+'UmeanPlusLoc'+str(xloc)+'.png',yplus,Ubar/utau,[Lowlim,Uplim,'y'],'-r',2,'xlog',[0.001,520],[0.001,21.2],r'$y^+$',r'$\overline{U}^+$')
		AF.plot2D(plotinpts)

		Lowlim = (Ubar-MeanVar['tfac']*np.sqrt(UbarVar/Nsamp))/(Umax)
		Uplim = (Ubar+MeanVar['tfac']*np.sqrt(UbarVar/Nsamp))/(Umax)		
		plotinpts = AF.inputsPlot(plot_path+'UmeanIlLoc'+str(xloc)+'.png',Ubar/Umax,MeanVar['profsMean']['y'][xloc],[Lowlim,Uplim,'x'],'-r',2,'none',[-0.1,1],[0,2],r'$y$',r'$\overline{U}/U_{max}$')
		AF.plot2D(plotinpts)

	#uv
		uv = -MeanVar['profsMean']['uv'][xloc]
		uvVar = MeanVar['profsVar']['uv'][xloc]
		Lowlim = (uv-MeanVar['tfac']*np.sqrt(uvVar/Nsamp))/(utau)**2
		Uplim = (uv+MeanVar['tfac']*np.sqrt(uvVar/Nsamp))/(utau)**2

		plotinpts = AF.inputsPlot(plot_path+'uvPlusLoc'+str(xloc)+'.png',uv/utau**2,yplus,[Lowlim,Uplim,'x'],'-r',2,'none',[0,1],[0.0,520],r'$-\overline{uv}^+$',r'$y^+$')
		AF.plot2D(plotinpts)

		Lowlim = (uv-MeanVar['tfac']*np.sqrt(uvVar/Nsamp))/Umax**2
		Uplim = (uv+MeanVar['tfac']*np.sqrt(uvVar/Nsamp))/Umax**2

		plotinpts = AF.inputsPlot(plot_path+'uvIlYLoc'+str(xloc)+'.png',uv/Umax**2,MeanVar['profsMean']['y'][xloc],[Lowlim,Uplim,'x'],'-r',2,'none',[0,0.015],[0.0,2.0],r'$-\overline{uv}/U_{max}^2$',r'$y$')
		AF.plot2D(plotinpts)

	#TKE
		TKE = MeanVar['profsMean']['TKE'][0]
		TKEVar = MeanVar['profsVar']['TKE'][0]
		Lowlim = (TKE-MeanVar['tfac']*np.sqrt(TKEVar/Nsamp))/(utau)**2
		Uplim = (TKE+MeanVar['tfac']*np.sqrt(TKEVar/Nsamp))/(utau)**2

		plotinpts = AF.inputsPlot(plot_path+'TKEPlusLoc'+str(xloc)+'.png',TKE/utau**2,yplus,[Lowlim,Uplim,'x'],'-r',2,'none',[0,6],[0.0,520],r'$TKE^+$',r'$y^+$')
		AF.plot2D(plotinpts)																								#[0,30] for square pillars

		Lowlim = (TKE-MeanVar['tfac']*np.sqrt(TKEVar/Nsamp))/(Umax)**2
		Uplim = (TKE+MeanVar['tfac']*np.sqrt(TKEVar/Nsamp))/(Umax)**2

		plotinpts = AF.inputsPlot(plot_path+'TKEIlLoc'+str(xloc)+'.png',TKE/Umax**2,MeanVar['profsMean']['y'][xloc],[Lowlim,Uplim,'x'],'-r',2,'none',[0,0.05],[0.0,2],r'$TKE/U_{max}^2$',r'$y$')
		AF.plot2D(plotinpts)


SpSamp = 1 	#inorder to save memory, considered only 1 periodic streamwise locations for the simple channel
			#SpSamp = 4 for square bars case


data_path="/home/woody/iwst/iwst087h/cases/simpChann/restart1/simpChannStatsEvaltd/"
#data_path="/home/woody/iwst/iwst087h/cases/checkrough3DCorr/restart1/postProcWorking/timepntSrs/"
inputParams = AF.inputsTsrs(data_path,TsrsNf,SpSamp,64,228,cfdnc,"restart1")	#creating the time series data from the Nek files into python binary files


if Tsrs:
	AF.timeSeries(inputParams)
	dataSpectra = tstats.spectraYZ(inputParams) #computes spectra based on the time series data from nek5000 for YZ plane

	for xloc in range(SpSamp):
		utau = np.sqrt(MeanVar['profsMean']['nu']*np.abs(MeanVar['profsMean']['dUdy'][xloc,0]))
		E = (dataSpectra['specMean']['phiuu'][:,:,xloc]+dataSpectra['specMean']['phivv'][:,:,xloc]+dataSpectra['specMean']['phiww'][:,:,xloc])
		EVar = (dataSpectra['specVar']['phiuuVar'][:,:,xloc]+dataSpectra['specVar']['phivvVar'][:,:,xloc]+dataSpectra['specVar']['phiwwVar'][:,:,xloc])

		Lowlim = E-dataSpectra['tfac']*np.sqrt(EVar/TsrsNf)
		Uplim  = E+dataSpectra['tfac']*np.sqrt(EVar/TsrsNf)

		indx = np.abs(dataSpectra['y']*utau/MeanVar['profsMean']['nu'] - 38).argmin() #plotting at y^+ = 38

		plotinpts = AF.inputsPlot(plot_path+'EYplusLoc'+str(xloc)+'.png',dataSpectra['kz']*MeanVar['profsMean']['nu']/utau,E[:,indx]/utau**2,[Lowlim[:,indx]/utau**2,Uplim[:,indx]/utau**2,'y'],'-r',2,'loglog',[0.001,0.1],[0.01,150],r'$\kappa_z^+$',r'$E^+$')

		AF.plot2D(plotinpts)

		Umax = np.max(MeanVar['profsMean']['U'][xloc])

		plotinpts = AF.inputsPlot(plot_path+'EIlLoc'+str(xloc)+'.png',dataSpectra['kz'],E[:,indx]/Umax**2,[Lowlim[:,indx]/Umax**2,Uplim[:,indx]/Umax**2,'y'],'-r',2,'loglog',[0.001,0.1],[0.01,150],r'$\kappa_z$',r'$E$')

		AF.plot2D(plotinpts)


#Plotting


