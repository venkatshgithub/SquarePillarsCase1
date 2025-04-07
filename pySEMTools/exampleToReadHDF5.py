import sys
sys.path.append("/home/hpc/iwst/iwst087h/postProcess/")
sys.path.append("/home/hpc/iwst/iwst087h/postProcess/modules/")
import os
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from pdb import set_trace
import auxillaryFunctions as AF
import matplotlib as mpl
import pickle
from matplotlib.ticker import FuncFormatter, MultipleLocator
import h5py

mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['font.family'] = 'STIXGeneral'
DPI = 400


# Set the path to the directory at which `int_fld` files are located for bodyfitted
data_path1="/lustre/iwst/iwst087h/case1PRfnd/postProcAll3171/pySEMIntrp/"
plot_path1="/lustre/iwst/iwst087h/case1PRfnd/postProcAll3171/plots/"

# Set the path to the directory at which `int_fld` files are located for AMRNekNekEq
data_path2="/lustre/iwst/iwst087h/amrequvn2/amreqn2/lower/pySEMIntrp/"
plot_path2="/lustre/iwst/iwst087h/amrequvn2/amreqn2/plots/"

data_path3="/lustre/iwst/iwst087h/c1AMRManjstd/postProc26390/pySEMIntrp/"
plot_path3="/lustre/iwst/iwst087h/c1AMRManjstd/postProc26390/plots/"

# Set the path to the directory at which `int_fld` files are located for bodyfitted
data_path4="/lustre/iwst/iwst087h/finfin/postProcAll3171/pySEMIntrp/"
plot_path4="/lustre/iwst/iwst087h/finfin/postProcAll3171/plots/"


if not os.path.exists(plot_path1):
    os.makedirs(plot_path1)

if not os.path.exists(plot_path2):
    os.makedirs(plot_path2)    

if not os.path.exists(plot_path3):
    os.makedirs(plot_path3)  

if not os.path.exists(plot_path4):
    os.makedirs(plot_path4)  

#accessing coords
c1PRfndCoord = h5py.File(data_path1+"coordinates_stspostProcAll31710_f00001.hdf5",'r')
NNG2n2Coord = h5py.File(data_path2+"coordinates_stslower0_f00001.hdf5",'r') 
NCBCoord = h5py.File(data_path3+"coordinates_stspostProc263900_f00001.hdf5",'r')
finfinCoord = h5py.File(data_path4+"coordinates_stspostProcAll31710_f00001.hdf5",'r')

# accessing mean
c1PRfndMean = h5py.File(data_path1+"stspostProcAll31710_f00001.hdf5",'r')
NNG2n2Mean = h5py.File(data_path2+"stslower0_f00001.hdf5",'r')
NCBMean = h5py.File(data_path3+"stspostProc263900_f00001.hdf5",'r')
finfinMean = h5py.File(data_path4+"stspostProcAll31710_f00001.hdf5",'r')

# accessing dervs
c1PRfndDerv = h5py.File(data_path1+"stspostProcAll31710_f00002.hdf5",'r')
NNG2n2Derv = h5py.File(data_path2+"stslower0_f00002.hdf5",'r')
NCBDerv = h5py.File(data_path3+"stspostProc263900_f00002.hdf5",'r')
finfinDerv = h5py.File(data_path4+"stspostProcAll31710_f00002.hdf5",'r')

data_path = "/home/woody/iwst/iwst087h/cases/case1PostProcFiles/cmbndpckls/"
plot_path = "/lustre/iwst/iwst087h/ImgPaperPlts/dragPlts/"

if not os.path.exists(plot_path):
    os.makedirs(plot_path)  


with open(data_path+"case1PRfnd_MeanVarNew.pickle",'rb') as file1:
	c1PRfnd = pickle.load(file1)


with open(data_path+"neknekamreqn2.pickle",'rb') as file3: #neknek99kn2_260To360.pickle
	NNG2n2 = pickle.load(file3)	


with open(data_path+"c1AMRManjstdWall.pickle",'rb') as file5:
	NCB = pickle.load(file5)	

with open(data_path+"c1finfin.pickle",'rb') as file2:
	finfin = pickle.load(file2)	


Tsamp = 9	# Enter the number of int_fld files
SpSamp  = 10 # Enter the spatial periodicity number, in the square pillars case, it will be number of pillars
Nloc=4 #number of individual spatial locations
Nsamp = Tsamp*SpSamp # sampling size would be number of int_fld files (time stamp files) and spatial periodicity
cfdnc = 0.95 #confidence interval for the UQ
lambdaK = 0.8
width=0.1
Np=10
nuVal = 0.0001


inputParams = AF.inputsUQ(data_path,Tsamp,SpSamp,Nloc,Nsamp,cfdnc)

#Code 

Ubc1PR = []
UbNCB = []
UbNNG2n2 = []
UbFnfn = []


for xloc in range(Nloc):
#Umean
	#c1PRnfd
	Ubar = c1PRfnd['profsMean']['U'][xloc]
	Ublk = np.trapezoid(Ubar,c1PRfnd['profsMean']['y'][xloc])/np.trapezoid(np.ones(np.size(Ubar)),c1PRfnd['profsMean']['y'][xloc])
	UbarVar = c1PRfnd['profsVar']['U'][xloc]
	Umax = np.max(c1PRfnd['profsMean']['U'][xloc])

	print("The Ublk for c1PRfnd is "+str(Ublk)+" for xloc "+str(xloc))
	print("The Umax for c1PRfnd is "+str(Umax)+" for xloc "+str(xloc))
	
	Ubc1PR.append(Ublk)

	#finfin
	Ubar = finfin['profsMean']['U'][xloc]
	Ublk = np.trapezoid(Ubar,finfin['profsMean']['y'][xloc])/np.trapezoid(np.ones(np.size(Ubar)),finfin['profsMean']['y'][xloc])
	UbarVar = finfin['profsVar']['U'][xloc]
	Umax = np.max(finfin['profsMean']['U'][xloc])

	print("The Ublk for finfin is "+str(Ublk)+" for xloc "+str(xloc))
	print("The Umax for finfin is "+str(Umax)+" for xloc "+str(xloc))
	
	UbFnfn.append(Ublk)

	#NCB
	Ubar = NCB['profsMean']['U'][xloc]
	Ublk = np.trapezoid(Ubar,NCB['profsMean']['y'][xloc])/np.trapezoid(np.ones(np.size(Ubar)),NCB['profsMean']['y'][xloc])
	UbarVar = NCB['profsVar']['U'][xloc]
	Umax = np.max(NCB['profsMean']['U'][xloc])
	
	print("The Ublk for NCB is "+str(Ublk)+" for xloc "+str(xloc))
	print("The Umax for NCB is "+str(Umax)+" for xloc "+str(xloc))

	UbNCB.append(Ublk)

	#NNG2n2
	Ubar = NNG2n2['profsMean']['U'][xloc]
	Ublk = np.trapezoid(Ubar,NNG2n2['profsMean']['y'][xloc])/np.trapezoid(np.ones(np.size(Ubar)),NNG2n2['profsMean']['y'][xloc])
	UbarVar = NNG2n2['profsVar']['U'][xloc]
	Umax = np.max(NNG2n2['profsMean']['U'][xloc])
	
	print("The Ublk for NNG2n2 is "+str(Ublk)+" for xloc "+str(xloc))
	print("The Umax for NNG2n2 is "+str(Umax)+" for xloc "+str(xloc))

	UbNNG2n2.append(Ublk)




#c1PRfnd

c1PRfndH5 = AF.hdf5ToDic(c1PRfndCoord,c1PRfndDerv,list(c1PRfndDerv.keys()))
NCBH5 = AF.hdf5ToDic(NCBCoord,NCBDerv,list(NCBDerv.keys()))
NNG2n2H5 = AF.hdf5ToDic(NNG2n2Coord,NNG2n2Derv,list(NNG2n2Derv.keys()))
FnfnH5 = AF.hdf5ToDic(finfinCoord,finfinDerv,list(finfinDerv.keys()))

c1PRfndCoord.close()
c1PRfndDerv.close()
c1PRfndMean.close()

NCBCoord.close()
NCBDerv.close()
NCBMean.close()

NNG2n2Derv.close()
NNG2n2Coord.close()
NNG2n2Mean.close()

finfinCoord.close()
finfinDerv.close()
finfinMean.close()
