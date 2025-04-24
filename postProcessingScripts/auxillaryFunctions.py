import sys
import os
import numpy as np
import matplotlib.pyplot as plt
sys.path.append("./modules/")
from reader_int_fld import read_int_fld
from reader_pts_fld import read_int_fld as read_pnt_fld
from pymech.neksuite import readnek
from scipy import stats
import pickle
from scipy.signal import savgol_filter
from pdb import set_trace
from scipy.ndimage import gaussian_filter
import matplotlib as mpl
from matplotlib.ticker import FuncFormatter, MultipleLocator
from _interface import dbMaker,read_pp_inputs
import turbStats
import plotter
from matplotlib.ticker import MaxNLocator
import h5py

mpl.rcParams['mathtext.fontset'] = 'stix'
mpl.rcParams['font.family'] = 'STIXGeneral'


class inputsUQ:
    """class containing data of the UQ evaluation"""

    def __init__(self,dataPath,Tsamp,Spsamp,Nloc,Nsamp,cfdnc):
        self.dataPath = dataPath
        self.Tsamp = Tsamp
        self.SpSamp = Spsamp
        self.Nloc = Nloc
        self.cfdnc = cfdnc
        self.Nsamp = Nsamp


class inputsTsrs:
    """class containing data of the Time series"""

    def __init__(self,dataPath,Nfiles,nxpnt,nypnt,nzpnt,cfdnc,case):
        self.dPath = dataPath
        self.Nfiles = Nfiles
        self.nxpnt = nxpnt
        self.nypnt = nypnt
        self.nzpnt = nzpnt
        self.cfdnc = cfdnc
        self.caseName = case     

def dat_read(fname,LnOmt,numcol,dlim):
	with open(fname,'r') as file:
		lines = file.readlines()
	lines = lines[LnOmt:]
	var1 = np.zeros(len(lines))
	var2 = np.zeros(len(lines))
	for count in range(len(lines)):
		string = lines[count].strip().split(dlim)
		var1[count] = float(string[0])
		var2[count] = float(string[1])
	return{'var1':var1,'var2':var2}

class inputsPlot:

    def __init__(self,fname,xvar,yvar,Lim,lneStyle,color,lneWdth,axScale,xlim,ylim,xlbl,ylbl):
    	self.Fname=fname
    	self.x = xvar
    	self.y = yvar
    	self.Lstyle = lneStyle
    	self.color = color
    	self.Lwdth = lneWdth
    	self.axScale = axScale
    	self.xlim = xlim
    	self.ylim = ylim
    	self.xlbl = xlbl
    	self.ylbl = ylbl
    	self.lowLim = Lim[0]
    	self.upLim = Lim[1]
    	self.varAx = Lim[2]

class inputsPlotContour:

	def __init__(self,fname,xvar,yvar,cntvar,clrRnge,axScale,xlim,ylim,xlbl,ylbl,cbarlbl,cbarType):
		self.Fname=fname
		self.x=xvar
		self.y=yvar
		self.cvar=cntvar
		self.crnge=clrRnge
		self.xlim=xlim
		self.ylim=ylim
		self.xlbl=xlbl 
		self.ylbl=ylbl
		self.clbl=cbarlbl
		if "--" in cbarType:
			self.lnStyle = 'dashed'
			self.cbtype = cbarType[-1]
		elif "-" in cbarType:
			self.lnStyle = 'solid'
			self.cbtype = cbarType[-1]
		else:
			print('just works only for solid and dashed at the moment')
			self.cbtype=cbarType[-1]
			self.lnStyle='solid'
		self.axScale = axScale

class inputsPlotContourQuiv:

	def __init__(self,fname,xvar,yvar,cntvar,u,v,clrRnge,axScale,xlim,ylim,xlbl,ylbl,cbarlbl,cbarType):
		self.Fname=fname
		self.x=xvar
		self.y=yvar
		self.cvar=cntvar
		self.crnge=clrRnge
		self.xlim=xlim
		self.ylim=ylim
		self.xlbl=xlbl 
		self.ylbl=ylbl
		self.clbl=cbarlbl
		self.cbtype=cbarType
		self.axScale = axScale
		self.u = u
		self.v = v

class HDF5Data:
	#HDF5Data(file3['xyz']).get_data() will get data of 'xyz' key
    def __init__(self, dataset):
        # Store the data as an attribute
        self.data = dataset[:]
        self.shape = dataset.shape
        self.attrs = dataset.attrs  # Optional: store attributes if needed

    def get_data(self):
        return self.data

    def get_shape(self):
        return self.shape

    def get_attributes(self):
        return self.attrs

def hdf5ToDic(coords,data,varbs):

	varDic = {}

	varDic['x'] = (HDF5Data(coords['xyz']).get_data())[:,0]
	varDic['y'] = (HDF5Data(coords['xyz']).get_data())[:,1]
	varDic['z'] = (HDF5Data(coords['xyz']).get_data())[:,2]

	for var in varbs:
		varDic[var] = (HDF5Data(data[var]).get_data())[:]

	varDic['nu'] = 0.0001

	return varDic

def periodicSegmntns(data,lenPerd,Nrep):

	dataPerd = {}
	for var in data.keys():
		if var == 'nu' or var== 'x' or var == 'y' :
			continue
		else:
			dataVar = []
			for repEl in range(Nrep):
				indxEnd = np.argmin(np.abs(data['x']-(lenPerd*(repEl+1))))
				indxStr = np.argmin(np.abs(data['x']-(lenPerd*(repEl))))
				lenIndcs = indxEnd-indxStr
				if repEl>0 and lenIndcs<np.size(dataVar[0]):
					indxEnd = indxEnd+(np.size(dataVar[0])-lenIndcs)
				elif repEl>0 and lenIndcs>np.size(dataVar[0]):
					indxEnd = indxEnd-(lenIndcs-np.size(dataVar[0]))
				dataVar.append(data[var][indxStr:indxEnd])
			dataPerd[var]=dataVar
	dataPerd['nu'] = data['nu']
	dataPerd['x'] = data['x'][:lenIndcs]
	dataPerd['y'] = data['y'][:lenIndcs]
	return dataPerd

def averaging(data,Offset):
	dataOut = {}
	for var in data.keys():
		dataVar =[]
		if var =='nu' or var=='x' or var=='y':
			continue
		else:
			for Nperd in range(np.shape(data[var])[0]):
				#dataVar.append(savgol_filter(data[var][Nperd],5,3))
				dataVar.append(data[var][Nperd])
		#dataOut[var] = savgol_filter(np.mean(dataVar,axis=0),5,3)
		dataOut[var] = np.mean(dataVar,axis=0)

	dataOut['x'] = data['x']
	dataOut['y'] = data['y']
	dataOut['nu']=data['nu']

	for var in data.keys():

		if var=='x' or var=='nu':
			continue
		else:
			if Offset<0:
				tmp = np.zeros(np.size(dataOut['x']))
				indxOffst = np.argmin(np.abs(dataOut['x']+Offset))
				tmp[indxOffst:] = dataOut[var][:-indxOffst]
				tmp[:indxOffst] = dataOut[var][-indxOffst:]
				dataOut[var] = tmp
			elif Offset>0:
				tmp = np.zeros(np.size(dataOut['x']))
				indxOffst = np.argmin(np.abs(dataOut['x']-Offset))
				tmp[-indxOffst:] = dataOut[var][:indxOffst]
				tmp[:indxOffst] = dataOut[var][-indxOffst:]
				dataOut[var] = tmp				
			else:
				continue


	return dataOut

def plotCmp(desrVal,refVal):

	if np.shape(desrVal)!= np.shape(refVal):
		raise Exception(f"The provided arrays are not equal in size")
	else:
		perc = 100*np.abs((desrVal-refVal)/refVal)

	return perc

def UQEval(Inparams):
	tfac = stats.t.ppf(1-(1-Inparams.cfdnc)*0.5, Inparams.Nsamp)

	Profs = {}
	Walls = {}

	params=read_pp_inputs(Inparams.dataPath+'inputsPost.in')

	# Construct databases (dictionaries) from the data read from 'int_fld'
	#   The data contain 'stats' & 'derivative' fields and the coordinates of the interpolation points.
	nx=len(params['xpvrt'])
	ny=params['npvrt']
	npwall = params['npwall']
	nu=params['nu']
	rho=params['rho']



	for fno in range(1,Inparams.Tsamp+1):
		data=read_int_fld(Inparams.dataPath+'int_fld'+str(fno))
		print(data.__dict__.keys())   #list of the keys
		dbProfs_in,dbWall_in=dbMaker(data,nx,ny,npwall)
		dbProfs=turbStats.comp(dbProfs_in,nu,rho)   #profiles at different streamwise locations	
		dbWall=turbStats.comp(dbWall_in,nu,rho)     #along a part of the bottom wall of the periodic hill
		Profs.update({str(fno):dbProfs})
		Walls.update({str(fno):dbWall})

	data=read_int_fld(Inparams.dataPath+'int_fldSpec')
	print(data.__dict__.keys())   #list of the keys
	dbProfs_in,dbWall_in=dbMaker(data,nx,ny,npwall)
	dbProfs=turbStats.comp(dbProfs_in,nu,rho)   #profiles at different streamwise locations	
	dbWall=turbStats.comp(dbWall_in,nu,rho)     #along a part of the bottom wall of the periodic hill
	Profs.update({'Spec':dbProfs})
	Walls.update({'Spec':dbWall})

	dbProfsMean = {}
	dbProfsVar = {}
	dbWallMean = {}
	dbWallVar = {}


	for var in dbWall.keys():
		MeanTmp = np.zeros(np.shape(dbWall['x'])[0])
		VarTmp = np.zeros(np.shape(dbWall['x'])[0])
		if var=='x' or var=='y' or var=='nu':
			continue
		else:
			tmpProf = np.zeros((Inparams.Tsamp,np.shape(dbWall['x'])[0]))
			for tsmp in range(Inparams.Tsamp):
				tmpProf[tsmp,:]=Walls[str(tsmp+1)][var]

			MeanTmp = np.mean(tmpProf,axis=0)
			VarTmp = np.var(tmpProf,axis=0)
		dbWallMean[var] = MeanTmp
		dbWallVar[var] = VarTmp

	dbWallMean['x'] = dbWall['x']
	dbWallVar['x'] = dbWall['x']

	dbWallMean['y'] = dbWall['y']
	dbWallVar['y'] = dbWall['y']

	dbWallMean['nu'] = dbWall['nu']
	dbWallVar['nu'] = dbWall['nu']

	for var in dbProfs.keys():
		MeanTmp = np.zeros((Inparams.Nloc,np.shape(dbProfs['x'])[1]))
		VarTmp = np.zeros((Inparams.Nloc,np.shape(dbProfs['x'])[1]))
		if var=='x' or var=='nu':
			continue
		else:
			tmpProfs = []
			for numPrfs in range(Inparams.Nloc):
				tmpProfs.append(np.zeros((Inparams.Nsamp,np.shape(dbProfs[var])[1])))
			for tsmp in range(Inparams.Tsamp):
				for locsmp in range(Inparams.SpSamp):
					for numPrfs in range(Inparams.Nloc):
						tmpProfs[numPrfs][Inparams.SpSamp*tsmp+locsmp,:] = Profs[str(tsmp+1)][var][numPrfs+int((locsmp)*Inparams.Nloc),:]


		for numPrfs in range(Inparams.Nloc):
			MeanTmp[numPrfs,:] = np.mean(tmpProfs[numPrfs],axis=0)
			VarTmp[numPrfs,:] = np.var(tmpProfs[numPrfs],axis=0,ddof=1)

		dbProfsMean[var] = MeanTmp
		dbProfsVar[var] = VarTmp

	dbProfsMean['x'] = dbProfs['x']
	dbProfsMean['nu'] = nu

	dbProfsVar['x'] = dbProfs['x']
	dbProfsVar['nu'] = nu

	return {"profsMean":dbProfsMean,'profsVar':dbProfsVar,'tfac':tfac,'wallMean':dbWallMean,'wallVar':dbWallVar}

def timNekMerger(inptArgL,inptArgU):	#takes two input arguments assigned to lower and upper


	for fNo in range(1,inptArgL.Nfiles+1,1):
		fnamL = inptArgL.dPath+inptArgL.caseName+"0.f"+str(fNo).zfill(5)
		dataLow = read_pnt_fld(fnamL)
		fnamU = inptArgU.dPath+inptArgU.caseName+"0.f"+str(fNo).zfill(5)
		dataUp  = read_pnt_fld(fnamU)

		x_L, y_L, z_L, ux_L, uy_L, uz_L, P_L, omgX_L, omgY_L, omgZ_L = ([[] for _ in range(dataLow.ntsnap)] for i in range(10))
		x_U, y_U, z_U, ux_U, uy_U, uz_U, P_U, omgX_U, omgY_U, omgZ_U = ([[] for _ in range(dataUp.ntsnap)] for i in range(10))


		for snap in range(dataLow.ntsnap):
			for nPnt in range(dataLow.npoints):
				data_pos=getattr(dataLow.pset[nPnt],'pos')
				x_L[snap].append(data_pos[0])
				y_L[snap].append(data_pos[1])
				z_L[snap].append(data_pos[2])
				data_fld=getattr(dataLow.pset[nPnt],'fld')
				ux_L[snap].append(data_fld[snap][0])
				uy_L[snap].append(data_fld[snap][1])
				uz_L[snap].append(data_fld[snap][2])
				P_L[snap].append(data_fld[snap][3])
				omgX_L[snap].append(data_fld[snap][4])
				omgY_L[snap].append(data_fld[snap][5])
				omgZ_L[snap].append(data_fld[snap][6])

			for nPnt in range(dataUp.npoints):
				data_pos=getattr(dataUp.pset[nPnt],'pos')
				x_U[snap].append(data_pos[0])
				y_U[snap].append(data_pos[1])
				z_U[snap].append(data_pos[2])
				data_fld=getattr(dataUp.pset[nPnt],'fld')
				ux_U[snap].append(data_fld[snap][0])
				uy_U[snap].append(data_fld[snap][1])
				uz_U[snap].append(data_fld[snap][2])
				P_U[snap].append(data_fld[snap][3])
				omgX_U[snap].append(data_fld[snap][4])
				omgY_U[snap].append(data_fld[snap][5])
				omgZ_U[snap].append(data_fld[snap][6])				

		x_L, y_L, z_L = np.asarray(x_L), np.asarray(y_L), np.asarray(z_L)
		ux_L, uy_L, uz_L, P_L = np.asarray(ux_L), np.asarray(uy_L), np.asarray(uz_L), np.asarray(P_L)
		omgX_L, omgY_L, omgZ_L = np.asarray(omgX_L), np.asarray(omgY_L), np.asarray(omgZ_L)

		x_U, y_U, z_U = np.asarray(x_U), np.asarray(y_U), np.asarray(z_U)
		ux_U, uy_U, uz_U, P_U = np.asarray(ux_U), np.asarray(uy_U), np.asarray(uz_U), np.asarray(P_U)
		omgX_U, omgY_U, omgZ_U = np.asarray(omgX_U), np.asarray(omgY_U), np.asarray(omgZ_U)


		x2DL, y2DL, z2DL, ux2DL, uy2DL, uz2DL, P2DL, omgX2DL, omgY2DL, omgZ2DL =  ([[] for _ in range(dataLow.ntsnap)] for i in range(10))
		x2DU, y2DU, z2DU, ux2DU, uy2DU, uz2DU, P2DU, omgX2DU, omgY2DU, omgZ2DU =  ([[] for _ in range(dataUp.ntsnap)] for i in range(10))


		for snap in range(dataLow.ntsnap):

			y2DL[snap] = np.reshape(y_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F')
			z2DL[snap] = np.reshape(z_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F')

			ux2DL[snap]  = np.reshape(ux_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F')  
			uy2DL[snap]  = np.reshape(uy_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 
			uz2DL[snap]  = np.reshape(uz_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 
			P2DL[snap]	= np.reshape(P_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 
			omgX2DL[snap] = np.reshape(omgX_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 
			omgY2DL[snap] = np.reshape(omgY_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 
			omgZ2DL[snap] = np.reshape(omgZ_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 

			x2DL[snap]= np.reshape(x_L[snap,np.argsort(x_L[snap])],(inptArgL.nypnt*inptArgL.nzpnt,inptArgL.nxpnt),order='F') 

			#upper
			y2DU[snap] = np.reshape(y_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F')
			z2DU[snap] = np.reshape(z_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F')

			ux2DU[snap]  = np.reshape(ux_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F')  
			uy2DU[snap]  = np.reshape(uy_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 
			uz2DU[snap]  = np.reshape(uz_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 
			P2DU[snap]	= np.reshape(P_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 
			omgX2DU[snap] = np.reshape(omgX_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 
			omgY2DU[snap] = np.reshape(omgY_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 
			omgZ2DU[snap] = np.reshape(omgZ_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 

			x2DU[snap]= np.reshape(x_U[snap,np.argsort(x_U[snap])],(inptArgU.nypnt*inptArgU.nzpnt,inptArgU.nxpnt),order='F') 


		del x_L,y_L,z_L,ux_L,uy_L,uz_L,P_L,omgX_L,omgY_L,omgZ_L
		del x_U,y_U,z_U,ux_U,uy_U,uz_U,P_U,omgX_U,omgY_U,omgZ_U

		x3DL = np.zeros((dataLow.ntsnap,inptArgL.nzpnt,inptArgL.nypnt,inptArgL.nxpnt),order='F')
		y3DL, z3DL, ux3DL, uy3DL, uz3DL, P3DL, omgX3DL, omgY3DL, omgZ3DL = (np.zeros_like(x3DL) for i in range(9))

		x3DU = np.zeros((dataUp.ntsnap,inptArgU.nzpnt,inptArgU.nypnt,inptArgU.nxpnt),order='F')
		y3DU, z3DU, ux3DU, uy3DU, uz3DU, P3DU, omgX3DU, omgY3DU, omgZ3DU = (np.zeros_like(x3DU) for i in range(9))		

		for snap in range(dataLow.ntsnap):
			for xloc in range(inptArgL.nxpnt):
				x3DL[snap][:,:,xloc] = np.reshape(x2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				z3DL[snap][:,:,xloc] = np.reshape(z2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				ux3DL[snap][:,:,xloc] = np.reshape(ux2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				uy3DL[snap][:,:,xloc] = np.reshape(uy2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				uz3DL[snap][:,:,xloc] = np.reshape(uz2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				omgX3DL[snap][:,:,xloc] = np.reshape(omgX2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				omgY3DL[snap][:,:,xloc] = np.reshape(omgY2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')
				omgZ3DL[snap][:,:,xloc] = np.reshape(omgZ2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')

				y3DL[snap][:,:,xloc] = np.reshape(y2DL[snap][np.argsort(y2DL[snap][:,xloc]),xloc],(inptArgL.nzpnt,inptArgL.nypnt),order='F')

			for xloc in range(inptArgU.nxpnt):
				x3DU[snap][:,:,xloc] = np.reshape(x2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				z3DU[snap][:,:,xloc] = np.reshape(z2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				ux3DU[snap][:,:,xloc] = np.reshape(ux2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				uy3DU[snap][:,:,xloc] = np.reshape(uy2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				uz3DU[snap][:,:,xloc] = np.reshape(uz2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				omgX3DU[snap][:,:,xloc] = np.reshape(omgX2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				omgY3DU[snap][:,:,xloc] = np.reshape(omgY2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')
				omgZ3DU[snap][:,:,xloc] = np.reshape(omgZ2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')

				y3DU[snap][:,:,xloc] = np.reshape(y2DU[snap][np.argsort(y2DU[snap][:,xloc]),xloc],(inptArgU.nzpnt,inptArgU.nypnt),order='F')


		del x2DL,y2DL,z2DL,ux2DL,uy2DL,uz2DL,P2DL,omgX2DL,omgY2DL,omgZ2DL
		del x2DU,y2DU,z2DU,ux2DU,uy2DU,uz2DU,P2DU,omgX2DU,omgY2DU,omgZ2DU

		for snap in range(dataLow.ntsnap):
			for xloc in range(inptArgL.nxpnt):
				for yloc in range(inptArgL.nypnt):
					x3DL[snap,:,yloc,xloc] = x3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]
					y3DL[snap,:,yloc,xloc] = y3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]	
					ux3DL[snap,:,yloc,xloc] = ux3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]	
					uy3DL[snap,:,yloc,xloc] = uy3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]									
					uz3DL[snap,:,yloc,xloc] = uz3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]	
					omgX3DL[snap,:,yloc,xloc] = omgX3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]	
					omgY3DL[snap,:,yloc,xloc] = omgY3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]									
					omgZ3DL[snap,:,yloc,xloc] = omgZ3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]					
								
					z3DL[snap,:,yloc,xloc] = z3DL[snap,np.argsort(z3DL[snap][:,yloc,xloc]),yloc,xloc]

			for xloc in range(inptArgU.nxpnt):
				for yloc in range(inptArgU.nypnt):
					x3DU[snap,:,yloc,xloc] = x3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]
					y3DU[snap,:,yloc,xloc] = y3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]	
					ux3DU[snap,:,yloc,xloc] = ux3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]	
					uy3DU[snap,:,yloc,xloc] = uy3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]									
					uz3DU[snap,:,yloc,xloc] = uz3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]	
					omgX3DU[snap,:,yloc,xloc] = omgX3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]	
					omgY3DU[snap,:,yloc,xloc] = omgY3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]									
					omgZ3DU[snap,:,yloc,xloc] = omgZ3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]					
								
					z3DU[snap,:,yloc,xloc] = z3DU[snap,np.argsort(z3DU[snap][:,yloc,xloc]),yloc,xloc]

		#limIndxL = np.max([np.abs(0.4-y3DL[10,10,-1,0]).argmin(),np.abs(0.4-y3DL[10,10,-1,1]).argmin(),np.abs(0.4-y3DL[10,10,-1,2]).argmin(),np.abs(0.4-y3DL[10,10,-1,3]).argmin()])
		#limIndxU = np.max([np.abs(0.4-y3DU[10,10,-1,0]).argmin(),np.abs(0.4-y3DU[10,10,-1,1]).argmin(),np.abs(0.4-y3DU[10,10,-1,2]).argmin(),np.abs(0.4-y3DU[10,10,-1,3]).argmin()])
		limIndx = np.max([np.abs(y3DU[10,10,0,0]-y3DL[10,10,:,0]).argmin(),np.abs(y3DU[10,10,0,1]-y3DL[10,10,:,1]).argmin(),np.abs(y3DU[10,10,0,2]-y3DL[10,10,:,2]).argmin(),np.abs(y3DU[10,10,0,3]-y3DL[10,10,:,3]).argmin()])
		#totLen = inptArgL.nypnt+inptArgU.nypnt-limIndx
		totLen = limIndx+inptArgU.nypnt

		x3D = np.zeros((dataLow.ntsnap,inptArgL.nzpnt,totLen,inptArgL.nxpnt),order='F')
		y3D, z3D, ux3D, uy3D, uz3D, P3D, omgX3D, omgY3D, omgZ3D = (np.zeros_like(x3D) for i in range(9))


		for xloc in range(inptArgL.nxpnt):
			limIndx = 1+np.abs(y3DL[10,10,:,xloc]-y3DU[10,10,0,xloc]).argmin()
			for snap in range(dataLow.ntsnap):
#				x3D[snap,:,:limIndx,xloc] = x3DL[snap,:,:limIndx,xloc]
				x3D[snap,:,:limIndx,xloc] = x3DL[snap,:,:limIndx,xloc]
				x3D[snap,:,limIndx-1:,xloc] = x3DU[snap,:,:,xloc]

#				y3D[snap,:,:inptArgL.nypnt,xloc] = y3DL[snap,:,:,xloc]
				y3D[snap,:,:limIndx,xloc] = y3DL[snap,:,:limIndx,xloc]				
				y3D[snap,:,limIndx-1:,xloc] = y3DU[snap,:,:,xloc]

#				z3D[snap,:,:inptArgL.nypnt,xloc] = z3DL[snap,:,:,xloc]
				z3D[snap,:,:limIndx,xloc] = z3DL[snap,:,:limIndx,xloc]				
				z3D[snap,:,limIndx-1:,xloc] = z3DU[snap,:,:,xloc]

#				ux3D[snap,:,:inptArgL.nypnt,xloc] = ux3DL[snap,:,:,xloc]
				ux3D[snap,:,:limIndx,xloc] = ux3DL[snap,:,:limIndx,xloc]
				ux3D[snap,:,limIndx-1:,xloc] = ux3DU[snap,:,:,xloc]


#				uy3D[snap,:,:inptArgL.nypnt,xloc] = uy3DL[snap,:,:,xloc]
				uy3D[snap,:,:limIndx,xloc] = uy3DL[snap,:,:limIndx,xloc]				
				uy3D[snap,:,limIndx-1:,xloc] = uy3DU[snap,:,:,xloc]


#				uz3D[snap,:,:inptArgL.nypnt,xloc] = uz3DL[snap,:,:,xloc]
				uz3D[snap,:,:limIndx,xloc] = uz3DL[snap,:,:limIndx,xloc]				
				uz3D[snap,:,limIndx-1:,xloc] = uz3DU[snap,:,:,xloc]


#				P3D[snap,:,:inptArgL.nypnt,xloc] = P3DL[snap,:,:,xloc]
				P3D[snap,:,:limIndx,xloc] = P3DL[snap,:,:limIndx,xloc]
				P3D[snap,:,limIndx-1:,xloc] = P3DU[snap,:,:,xloc]

#				omgX3D[snap,:,:limIndx,xloc] = omgX3DL[snap,:,:,xloc]
				omgX3D[snap,:,:limIndx,xloc] = omgX3DL[snap,:,:limIndx,xloc]				
				omgX3D[snap,:,limIndx-1:,xloc] = omgX3DU[snap,:,:,xloc]

#				omgY3D[snap,:,:limIndx,xloc] = omgY3DL[snap,:,:,xloc]
				omgY3D[snap,:,:limIndx,xloc] = omgY3DL[snap,:,:limIndx,xloc]
				omgY3D[snap,:,limIndx-1:,xloc] = omgY3DU[snap,:,:,xloc]

#				omgZ3D[snap,:,:limIndx,xloc] = omgZ3DL[snap,:,:,xloc]
				omgZ3D[snap,:,:limIndx,xloc] = omgZ3DL[snap,:,:limIndx,xloc]				
				omgZ3D[snap,:,limIndx-1:,xloc] = omgZ3DU[snap,:,:,xloc]				


		data3D = {'x3D':x3D,'y3D':y3D,'z3D':z3D,'ux3D':ux3D,'uy3D':uy3D,'uz3D':uz3D,'omgX3D':omgX3D,'omgY3D':omgY3D,'omgZ3D':omgZ3D,'P3D':P3D}

		with open(inptArgL.dPath+inptArgL.caseName[:3]+'data3D'+str(fNo).zfill(5)+'.pickle','wb') as file3:
			pickle.dump(data3D,file3,protocol=pickle.HIGHEST_PROTOCOL)

		print("created "+inptArgL.dPath+inptArgL.caseName[:3]+'data3D'+str(fNo).zfill(5)+'.pickle')



def timeSeries(inputArgs):


	for fNo in range(1,inputArgs.Nfiles+1,1):
		if os.path.isfile(inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle'):
			print(inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle'+ " exists")
		else:
			fname=inputArgs.dPath+inputArgs.caseName+"0.f"+str(fNo).zfill(5)
			data = read_pnt_fld(fname)

			x, y, z, ux, uy, uz, P, omgX, omgY, omgZ =  ([[] for _ in range(data.ntsnap)] for i in range(10))

			for snap in range(data.ntsnap):
				for nPnt in range(data.npoints):
					data_pos=getattr(data.pset[nPnt],'pos')
					x[snap].append(data_pos[0])
					y[snap].append(data_pos[1])
					z[snap].append(data_pos[2])
					data_fld=getattr(data.pset[nPnt],'fld')
					ux[snap].append(data_fld[snap][0])
					uy[snap].append(data_fld[snap][1])
					uz[snap].append(data_fld[snap][2])
					P[snap].append(data_fld[snap][3])
					omgX[snap].append(data_fld[snap][4])
					omgY[snap].append(data_fld[snap][5])
					omgZ[snap].append(data_fld[snap][6])

			x, y, z = np.asarray(x), np.asarray(y), np.asarray(z)
			ux, uy, uz, P = np.asarray(ux), np.asarray(uy), np.asarray(uz), np.asarray(P)
			omgX, omgY, omgZ = np.asarray(omgX), np.asarray(omgY), np.asarray(omgZ)

			x2D, y2D, z2D, ux2D, uy2D, uz2D, P2D, omgX2D, omgY2D, omgZ2D =  ([[] for _ in range(data.ntsnap)] for i in range(10))

			for snap in range(data.ntsnap):

				y2D[snap] = np.reshape(y[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F')
				z2D[snap] =	np.reshape(z[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F')

				ux2D[snap]  = np.reshape(ux[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F')  
				uy2D[snap]  = np.reshape(uy[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 
				uz2D[snap]  = np.reshape(uz[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 
				P2D[snap]	= np.reshape(P[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 
				omgX2D[snap] = np.reshape(omgX[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 
				omgY2D[snap] = np.reshape(omgY[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 
				omgZ2D[snap] = np.reshape(omgZ[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 

				x2D[snap]= np.reshape(x[snap,np.argsort(x[snap])],(inputArgs.nypnt*inputArgs.nzpnt,inputArgs.nxpnt),order='F') 

			del x,y,z,ux,uy,uz,P,omgX,omgY,omgZ

			x3D = np.zeros((data.ntsnap,inputArgs.nzpnt,inputArgs.nypnt,inputArgs.nxpnt),order='F')
			y3D, z3D, ux3D, uy3D, uz3D, P3D, omgX3D, omgY3D, omgZ3D = (np.zeros_like(x3D) for i in range(9))

			for snap in range(data.ntsnap):
				for xloc in range(inputArgs.nxpnt):
					x3D[snap][:,:,xloc] = np.reshape(x2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					z3D[snap][:,:,xloc] = np.reshape(z2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					ux3D[snap][:,:,xloc] = np.reshape(ux2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					uy3D[snap][:,:,xloc] = np.reshape(uy2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					uz3D[snap][:,:,xloc] = np.reshape(uz2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					omgX3D[snap][:,:,xloc] = np.reshape(omgX2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					omgY3D[snap][:,:,xloc] = np.reshape(omgY2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')
					omgZ3D[snap][:,:,xloc] = np.reshape(omgZ2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')

					y3D[snap][:,:,xloc] = np.reshape(y2D[snap][np.argsort(y2D[snap][:,xloc]),xloc],(inputArgs.nzpnt,inputArgs.nypnt),order='F')


			del x2D,y2D,z2D,ux2D,uy2D,uz2D,P2D,omgX2D,omgY2D,omgZ2D

			for snap in range(data.ntsnap):
				for xloc in range(inputArgs.nxpnt):
					for yloc in range(inputArgs.nypnt):
						x3D[snap,:,yloc,xloc] = x3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]
						y3D[snap,:,yloc,xloc] = y3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]	
						ux3D[snap,:,yloc,xloc] = ux3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]	
						uy3D[snap,:,yloc,xloc] = uy3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]									
						uz3D[snap,:,yloc,xloc] = uz3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]	
						omgX3D[snap,:,yloc,xloc] = omgX3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]	
						omgY3D[snap,:,yloc,xloc] = omgY3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]									
						omgZ3D[snap,:,yloc,xloc] = omgZ3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]					
								
						z3D[snap,:,yloc,xloc] = z3D[snap,np.argsort(z3D[snap][:,yloc,xloc]),yloc,xloc]

			data3D = {'x3D':x3D,'y3D':y3D,'z3D':z3D,'ux3D':ux3D,'uy3D':uy3D,'uz3D':uz3D,'omgX3D':omgX3D,'omgY3D':omgY3D,'omgZ3D':omgZ3D,'P3D':P3D}

			with open(inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle','wb') as file3:
				pickle.dump(data3D,file3,protocol=pickle.HIGHEST_PROTOCOL)

			print("created "+inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle')


def twoPntCorr2D(arr1,arr2,coordPln,refLoc):
	#takes two instantenous scalar arrays, coordinates on a plane and a refLoc and evaluates the 2-point space cross-correlations

	Nx = np.shape(coordPln)[0]
	Ny = np.shape(coordPln)[1]

	Nsnap = np.shape(arr1)[2]

	Rindx = np.argmin(np.abs(coordPln['x'][:,10]-refLoc[0]))
	Rindy = np.argmin(np.abs(coordPln['y'][10,:]-refLoc[1]))

	Ruu = np.zeros(np.shape(Nx,Ny))

	for sNo in range(Nsnap):
		Ruu += (arr1[Rindx,Rindy,sNo]*arr2[:,:,sNo])/np.sqrt((np.mean(arr1,axis=2))[Rindx,Rindy]**2)

	Ruu = np.mean(Ruu,axis=2)

	return Ruu


def mult2Dcontour_maker(inputParams):

	figDimen = np.array([12,9])
	DPI = 500
	textFontSize = 32
	gcaFontSize = 28
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	plt.setp(ax.get_xticklabels(),fontsize=textFontSize)
	plt.setp(ax.get_yticklabels(),fontsize=textFontSize)
	ax.set_xlabel(inputParams[0].xlbl,fontsize=gcaFontSize)
	ax.set_ylabel(inputParams[0].ylbl,fontsize=gcaFontSize)

	for cs in range(np.size(inputParams)):
		cnt=plt.contour(inputParams[cs].x,inputParams[cs].y,gaussian_filter(inputParams[cs].cvar,sigma=0.6),levels=inputParams[cs].crnge,colors=inputParams[cs].cbtype,linestyles=inputParams[cs].lnStyle,linewidths=2.5)	
	if inputParams[0].axScale=='xlog':
		plt.xscale('log')
	elif inputParams[0].axScale=='ylog':
		plt.yscale('log')
	elif inputParams[0].axScale=='loglog':
		plt.xscale('log')
		plt.yscale('log')
	#plt.clabel(cnt, inline= 1, fontsize=gcaFontSize, fmt='%1.2f')
	plt.xlim(inputParams[0].xlim)
	plt.ylim(inputParams[0].ylim)	
	plt.tight_layout()

	plt.savefig(inputParams[0].Fname,bbox_inches='tight',dpi=DPI)
	print("Saving file name : " + inputParams[0].Fname)
	plt.close()

def frame2Dcontour_maker(inputParams):

	figDimen = np.array([12,9])
	DPI = 500
	textFontSize = 32
	gcaFontSize = 28
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	plt.setp(ax.get_xticklabels(),fontsize=textFontSize)
	plt.setp(ax.get_yticklabels(),fontsize=textFontSize)
	ax.set_xlabel(inputParams.xlbl,fontsize=gcaFontSize)
	ax.set_ylabel(inputParams.ylbl,fontsize=gcaFontSize)
	cnt=plt.contourf(inputParams.x,inputParams.y,inputParams.cvar,inputParams.crnge,cmap=inputParams.cbtype,extend='both')	
	if inputParams.axScale=='xlog':
		plt.xscale('log')
	elif inputParams.axScale=='ylog':
		plt.yscale('log')
	elif inputParams.axScale=='loglog':
		plt.xscale('log')
		plt.yscale('log')
	plt.xlim(inputParams.xlim)
	plt.ylim(inputParams.ylim)
	cb = plt.colorbar(format="%2.2f",orientation='horizontal')
	cb.ax.tick_params(labelsize=gcaFontSize)
	cb.ax.set_xlabel(inputParams.clbl,fontsize=gcaFontSize-10)
	for cb in cnt.collections:
		cb.set_edgecolor("face")
	plt.tight_layout()
	plt.savefig(inputParams.Fname,bbox_inches='tight',dpi=DPI)
	print("Saving file name : " + inputParams.Fname)
	plt.close()

def frame2DcontourQuiv_maker(inputParams):

	figDimen = np.array([12,9])
	DPI = 500
	textFontSize = 32
	gcaFontSize = 28
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	plt.setp(ax.get_xticklabels(),fontsize=textFontSize)
	plt.setp(ax.get_yticklabels(),fontsize=textFontSize)
	ax.set_xlabel(inputParams.xlbl,fontsize=gcaFontSize)
	ax.set_ylabel(inputParams.ylbl,fontsize=gcaFontSize)
	cnt=plt.contourf(inputParams.x,inputParams.y,inputParams.cvar,inputParams.crnge,cmap=inputParams.cbtype,extend='both')	
	if inputParams.axScale=='xlog':
		plt.xscale('log')
	elif inputParams.axScale=='ylog':
		plt.yscale('log')
	plt.xlim(inputParams.xlim)
	plt.ylim(inputParams.ylim)
	cb = plt.colorbar(format="%2.2f",orientation='horizontal')
	cb.ax.tick_params(labelsize=gcaFontSize)
	cb.ax.set_xlabel(inputParams.clbl,fontsize=gcaFontSize-10)
	for cb in cnt.collections:
		cb.set_edgecolor("face")
	plt.quiver([inputParams.x,inputParams.y],inputParams.u,inputParams.v,pivot='mid',width=0.1)
	plt.tight_layout()
	plt.savefig(inputParams.Fname,bbox_inches='tight',dpi=DPI)
	print("Saving file name : " + inputParams.Fname)
	plt.close()


def plot2D(inputParams):

	figDimen = np.array([12,9])

	DPI = 500
	textFontSize = 28
	gcaFontSize = 24
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	Names  = {'FileName':inputParams.Fname}

	plt.ylim(ymin=(inputParams.ylim)[0],ymax=(inputParams.ylim)[1])
	plt.xlim(xmin=(inputParams.xlim)[0],xmax=(inputParams.xlim)[1])
	if inputParams.axScale=='xlog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,ms=5,markevery=10,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)	
		plt.xscale('log')	
	elif inputParams.axScale=='ylog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,ms=5,markevery=10,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)	
		plt.yscale('log')		
	elif inputParams.axScale=='loglog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,ms=5,markevery=10,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		plt.yscale('log')
		plt.xscale('log')
	else:
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,ms=5,markevery=10,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)


	if inputParams.ylbl==r'$\overline{U}^+$':
		ulinP = (inputParams.x[inputParams.x<15])
		ulogP = (1/0.41)*np.log(inputParams.x[np.where((inputParams.x>30)&(inputParams.x<200))])+5.2
		plt.semilogx(ulinP,ulinP,color='red',linestyle='dashdot',linewidth=inputParams.Lwdth-0.8)
		plt.semilogx(inputParams.x[np.where((inputParams.x>30)&(inputParams.x<200))],ulogP,color='red',linestyle='dashdot',linewidth=inputParams.Lwdth-0.8)

	plt.grid(True,which='both',linewidth=1)
	plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
	plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)
	ax.set_xlabel(inputParams.xlbl,fontsize=textFontSize)
	ax.set_ylabel(inputParams.ylbl,fontsize=textFontSize)
	plt.tight_layout()
	plt.savefig(Names['FileName'],dpi=DPI)
	print("Saving file name :" + Names['FileName'])
	plt.close()

def plot2DMult(inputParams):

	figDimen = np.array([12,9])

	DPI = 500
	textFontSize = 28
	gcaFontSize = 24
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	colors = ['r','g','b']
	Names  = {'FileName':inputParams[0].Fname}


	if inputParams[0].axScale=='xlog':
		for cs in range(np.size(inputParams)):
			plt.plot(inputParams[cs].x,inputParams[cs].y,inputParams[cs].Lstyle,color=inputParams[cs].color,ms=8,markevery=1,linewidth=inputParams[cs].Lwdth)
			if inputParams[cs].varAx=='x':
				plt.fill_betweenx(inputParams[cs].y,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)
			elif inputParams[cs].varAx=='y':
				plt.fill_between(inputParams[cs].x,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)	
		plt.xscale('log')	
	elif inputParams[0].axScale=='ylog':
		for cs in range(np.size(inputParams)):
			plt.plot(inputParams[cs].x,inputParams[cs].y,inputParams[cs].Lstyle,color=inputParams[cs].color,ms=8,markevery=1,linewidth=inputParams[cs].Lwdth)
			if inputParams[cs].varAx=='x':
				plt.fill_betweenx(inputParams[cs].y,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)
			elif inputParams[cs].varAx=='y':
				plt.fill_between(inputParams[cs].x,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)	
		plt.yscale('log')		
	elif inputParams[0].axScale=='loglog':
		for cs in range(np.size(inputParams)):
			plt.plot(inputParams[cs].x,inputParams[cs].y,inputParams[cs].Lstyle,color=inputParams[cs].color,ms=8,markevery=1,linewidth=inputParams[cs].Lwdth)
			if inputParams[cs].varAx=='x':
				plt.fill_betweenx(inputParams[cs].y,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)
			elif inputParams[cs].varAx=='y':
				plt.fill_between(inputParams[cs].x,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)
		plt.yscale('log')
		plt.xscale('log')
	else:
		for cs in range(np.size(inputParams)):
			plt.plot(inputParams[cs].x,inputParams[cs].y,inputParams[cs].Lstyle,color=inputParams[cs].color,ms=8,markevery=1,linewidth=inputParams[cs].Lwdth)	
			if inputParams[cs].varAx=='x':
				plt.fill_betweenx(inputParams[cs].y,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)
			elif inputParams[cs].varAx=='y':
				plt.fill_between(inputParams[cs].x,inputParams[cs].lowLim,inputParams[cs].upLim,color=inputParams[cs].color,alpha=0.4)


	if inputParams[0].ylbl==r'$\overline{U}^+$':

		ulinP = (inputParams[0].x[inputParams[0].x<15])
		ulogP = (1/0.41)*np.log(inputParams[0].x[np.where((inputParams[0].x>30)&(inputParams[0].x<200))])+5.2
		plt.semilogx(ulinP,ulinP,color='red',linestyle='dashdot',linewidth=inputParams[0].Lwdth-0.8)
		plt.semilogx(inputParams[0].x[np.where((inputParams[0].x>30)&(inputParams[0].x<200))],ulogP,color='red',linestyle='dashdot',linewidth=inputParams[0].Lwdth-0.8)



	plt.ylim(ymin=(inputParams[0].ylim)[0],ymax=(inputParams[0].ylim)[1])
	plt.xlim(xmin=(inputParams[0].xlim)[0],xmax=(inputParams[0].xlim)[1])
	plt.grid(True,which='both',linewidth=1)
	plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
	plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)
	ax.set_xlabel(inputParams[0].xlbl,fontsize=textFontSize)
	ax.set_ylabel(inputParams[0].ylbl,fontsize=textFontSize)
	plt.tight_layout()
	plt.savefig(Names['FileName'],dpi=DPI)
	print("Saving file name :" + Names['FileName'])
	plt.close()

def plot2DbarsMult(inputParams):

	figDimen = np.array([12,9])

	DPI = 500
	textFontSize = 28
	gcaFontSize = 24
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	colors = ['r','g','b']
	Names  = {'FileName':inputParams[0].Fname}

	width = 1./(np.size(inputParams))

	for cs in range(np.size(inputParams)):
		plt.bar(inputParams[cs].x+width*cs, inputParams[cs].y, color = inputParams[cs].color,width = width) 

	plt.grid(True,which='both',linewidth=1)
	plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
	plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)
	ax.set_xlabel(inputParams[0].xlbl,fontsize=textFontSize)
	ax.set_ylabel(inputParams[0].ylbl,fontsize=textFontSize)
	plt.xticks(np.arange(1,20,1)+width*0.5*np.size(inputParams),np.round(np.arange(0.1,2,0.1),1))
	plt.ylim(ymin=(inputParams[0].ylim)[0],ymax=(inputParams[0].ylim)[1])
	plt.xlim(xmin=(inputParams[0].xlim)[0],xmax=(inputParams[0].xlim)[1])
	plt.tight_layout()
	plt.savefig(Names['FileName'],dpi=DPI)
	print("Saving file name :" + Names['FileName'])
	plt.close()


def create_subplots(rows, cols, subplot_data, save_path=None):
	"""
	Creates a grid of subplots and populates each subplot based on the input data.
	
	Parameters:
	rows (int): The number of rows of subplots.
	cols (int): The number of columns of subplots.
	subplot_data (list): A list of dictionaries, each containing data and settings for a subplot.
						Each dictionary should contain the keys: 'title', 'x', 'y', 'xlabel', 'ylabel'.
	save_path (str): The path to save the figure. If None, the figure will not be saved.
	"""
	# Create a figure and axes arra
	fig, axes = plt.subplots(rows, cols, figsize=(cols*6, rows*5))
	DPI = 500
	textFontSize = 20
	gcaFontSize = 18
	colors = ['r','g','b']

	# Flatten axes array for easier indexing
	axes = axes.flatten()
    
	# Iterate over each subplot and its corresponding data
	for i, ax in enumerate(axes):
		if i < len(subplot_data):
			data = subplot_data[i]

			# Plot the data
			for cs in range(len(data)):
				ax.plot(data[cs].x,data[cs].y,data[cs].Lstyle,color=data[cs].color,ms=4,markevery=1,linewidth=data[cs].Lwdth-0.5)	
				if data[cs].varAx=='x':
					ax.fill_betweenx(data[cs].y,data[cs].lowLim,data[cs].upLim,color=data[cs].color,alpha=0.4)
				elif data[cs].varAx=='y':
					ax.fill_between(data[cs].x,data[cs].lowLim,data[cs].upLim,color=data[cs].color,alpha=0.4)
				if data[cs].axScale=='loglog':
					ax.set_yscale('log')
					ax.set_xscale('log')
				elif data[cs].axScale=='xlog':
					ax.set_xscale('log')
				elif data[cs].axScale=='ylog':
					ax.set_yscale('log')


			ax.grid(True,which='both',linewidth=1)
			plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
			plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)



			#ax.set_ylim(ymin=(inputParams[0].ylim)[0],ymax=(inputParams[0].ylim)[1])
			#ax.set_xlim(xmin=(inputParams[0].xlim)[0],xmax=(inputParams[0].xlim)[1])
			ax.set_ylim(data[0].ylim)
			ax.set_xlim(data[0].xlim)
			ax.set_xlabel(data[0].xlbl,fontsize=textFontSize)
      

			'''
			# Automatically adjust the x-tick labels
			ax.xaxis.set_major_locator(MaxNLocator(integer=True))  # Ensures integer ticks if applicable
			ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: '{:.2f}'.format(val)))  # Format ticks as integers
			
			# Automatically adjust the y-tick labels
			ax.yaxis.set_major_locator(MaxNLocator(integer=True))  # Ensures integer ticks on y-axis
			ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: '{:.2f}'.format(val)))  # Format y-ticks as integers
			'''
			# Add subplot caption (e.g., "(a)", "(b)", ...)
			if data[0].xlbl == r'$\overline{U}/U_{b}$':
				offset = int(0)
			elif data[0].xlbl == r'$-\overline{uv}/U_{b}^2$':
				offset = int(4)
			elif data[0].xlbl == r'$\mathrm{TKE}/U_{b}^2$':
				offset = int(8)
			else:
				offset = int(0)
			offset = int(4)
			caption = f"({chr(97 + offset+ i)})"  # Generate captions like (a), (b), (c), ...
			#ax.annotate(caption, xy=(-0.1, 1.05), xycoords='axes fraction', fontsize=20, color='black')
			ax.annotate(caption, xy=(0.5, -0.25), xycoords='axes fraction', fontsize=22, color='black', ha='center')
		if i==0:
			ax.set_ylabel(data[0].ylbl,fontsize=textFontSize)  

	# Adjust layout to avoid overlap
	plt.tight_layout()
	plt.savefig(save_path,dpi=DPI)
	plt.close()
	print("Saving file name :" + save_path)


def createContrSub(rows, cols, subplot_data, save_path=None):
	"""
	Creates a grid of subplots and populates each subplot based on the input data.
	
	Parameters:
	rows (int): The number of rows of subplots.
	cols (int): The number of columns of subplots.
	subplot_data (list): A list of dictionaries, each containing data and settings for a subplot.
						Each dictionary should contain the keys: 'title', 'x', 'y', 'xlabel', 'ylabel'.
	save_path (str): The path to save the figure. If None, the figure will not be saved.
	"""
	# Create a figure and axes arra
	fig, axes = plt.subplots(rows, cols, figsize=(cols*6, rows*5))
	DPI = 500
	textFontSize = 20
	gcaFontSize = 18
	colors = ['r','g','b']

	# Flatten axes array for easier indexing
	axes = axes.flatten()
    
	# Iterate over each subplot and its corresponding data
	for i, ax in enumerate(axes):
		if i < len(subplot_data):
			data = subplot_data[i]

			for cs in range(np.size(data)):
				cnt=ax.contour(data[cs].x,data[cs].y,gaussian_filter(data[cs].cvar,sigma=1),levels=data[cs].crnge,colors=data[cs].cbtype,linestyles=data[cs].lnStyle,linewidths=2.5)	
			
				if data[cs].axScale=='xlog':
					ax.set_xscale('log')
				elif data[cs].axScale=='ylog':
					ax.set_yscale('log')
				elif data[cs].axScale=='loglog':
					ax.set_xscale('log')
					ax.set_yscale('log')

	
			ax.grid(True,which='both',linewidth=1)
			plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
			plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)

			ax.set_ylim(data[0].ylim)
			ax.set_xlim(data[0].xlim)
			ax.set_xlabel(data[0].xlbl,fontsize=textFontSize)

			'''
			# Automatically adjust the x-tick labels
			ax.xaxis.set_major_locator(MaxNLocator(integer=True))  # Ensures integer ticks if applicable
			ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: '{:.2f}'.format(val)))  # Format ticks as integers
			
			# Automatically adjust the y-tick labels
			ax.yaxis.set_major_locator(MaxNLocator(integer=True))  # Ensures integer ticks on y-axis
			ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda val, pos: '{:.2f}'.format(val)))  # Format y-ticks as integers
			'''
			offset = int(8)
			caption = f"({chr(97 + offset+ i)})"  # Generate captions like (a), (b), (c), ...
			#ax.annotate(caption, xy=(-0.1, 1.05), xycoords='axes fraction', fontsize=20, color='black')
			ax.annotate(caption, xy=(0.5, -0.25), xycoords='axes fraction', fontsize=22, color='black', ha='center')
		if i==0:
			ax.set_ylabel(data[0].ylbl,fontsize=textFontSize)  
		
	# Adjust layout to avoid overlap
	plt.tight_layout()
	plt.savefig(save_path,dpi=DPI)
	plt.close()
	print("Saving file name :" + save_path)

'''
def plot2DSuperImpsd(inputParams):


	spac_q = 0.0075
	num_div = 3
	axNames = {'x':r'$-\overline{uv}/U^2_{max}$','y':r'$y$','xNames':np.arange(0,3,1)*num_div}
	axNames['xlabLocs'] = np.arange(axNames['xNames'][0],np.size(axNames['xNames'])*spac_q*num_div-spac_q,spac_q)
	axNames['xlabNames'] = ['$0$','','$0.015$']*np.size(axNames['xNames'])
	figDimen = np.array([36,12])

	textFontSize = 36
	gcaFontSize = 30
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	Names  = {'FileName':'Plot_uv_Superimposed_IL.png'}

	for lpos in range(0,3,1):
		plt.plot(-dbProfs['uv'][lpos,:]/np.max(dbProfs['U'][lpos,:])**2+lpos*num_div*spac_q,dbProfs['y'][lpos,:],'r-',linewidth=lineSpecs['wdt'])

	for lpos in range(3,6,1):
		plt.plot(-dbProfs['uv'][lpos,:]/np.max(dbProfs['U'][lpos,:])**2+(lpos-3)*num_div*spac_q,dbProfs['y'][lpos,:],'g-',linewidth=lineSpecs['wdt'])

for lpos in range(6,9,1):
	plt.plot(-dbProfs['uv'][lpos,:]/np.max(dbProfs['U'][lpos,:])**2+(lpos-6)*num_div*spac_q,dbProfs['y'][lpos,:],'b-',linewidth=lineSpecs['wdt'])

for lpos in range(9,12,1):
	plt.plot(-dbProfs['uv'][lpos,:]/np.max(dbProfs['U'][lpos,:])**2+(lpos-9)*num_div*spac_q,dbProfs['y'][lpos,:],'m-',linewidth=lineSpecs['wdt'])

for lpos in range(15,18,1):
	plt.plot(-dbProfs['uv'][lpos,:]/np.max(dbProfs['U'][lpos,:])**2+(lpos-15)*num_div*spac_q,dbProfs['y'][lpos,:],'k-',linewidth=lineSpecs['wdt'])	

for lpos in range(3):
	plt.axvline(x=lpos*num_div*spac_q,color='k',linestyle='dashdot',dashes=[1,4,10,4],linewidth=lineSpecs['wdt']-2.5)

plt.grid(True,which='both',linewidth=1)
plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)
plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)
plt.ylim(ymin=0.0,ymax=1.5)
plt.xlim(xmin=0.0)
plt.xlim(xmax=np.size(axNames['xNames'])*num_div*spac_q)
ax.set_xlabel(axNames['x'],fontsize=textFontSize)
ax.set_ylabel(axNames['y'],fontsize=textFontSize)
plt.xticks(axNames['xlabLocs'],axNames['xlabNames'],fontsize=gcaFontSize)
for i in range(np.size(names)):
	if i==0:
		ax.text(num_div*spac_q*0.3,1.52,names[i],fontsize=gcaFontSize)
	else:
		ax.text(num_div*spac_q*0.45+num_div*spac_q*i,1.52,names[i],fontsize=gcaFontSize)
plt.tight_layout()
plt.savefig(Names['FileName'],dpi=DPI)
print("Saving file name :" + Names['FileName'])
plt.close()
'''