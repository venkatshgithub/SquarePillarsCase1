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
from pdb import set_trace
import matplotlib as mpl
from matplotlib.ticker import FuncFormatter, MultipleLocator
from _interface import dbMaker,read_pp_inputs
import turbStats
import plotter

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


class inputsPlot:

    def __init__(self,fname,xvar,yvar,Lim,lneStyle,lneWdth,axScale,xlim,ylim,xlbl,ylbl):
    	self.Fname=fname
    	self.x = xvar
    	self.y = yvar
    	self.Lstyle = lneStyle
    	self.Lwdth = lneWdth
    	self.axScale = axScale
    	self.xlim = xlim
    	self.ylim = ylim
    	self.xlbl = xlbl
    	self.ylbl = ylbl
    	self.lowLim = Lim[0]
    	self.upLim = Lim[1]
    	self.varAx = Lim[2]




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


	for var in dbProfs.keys():
		MeanTmp = np.zeros((Inparams.Nloc,np.shape(dbProfs['x'])[1]))
		VarTmp = np.zeros((Inparams.Nloc,np.shape(dbProfs['x'])[1]))
		if var=='x' or var=='nu':
			continue
		else:
			tmpProfs = []
			for numPrfs in range(Inparams.Nloc):
				tmpProfs.append(np.zeros((np.shape(dbProfs[var])[0]*int(Inparams.Tsamp/Inparams.Nloc),np.shape(dbProfs[var])[1])))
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

	return {"profsMean":dbProfsMean,'profsVar':dbProfsVar,'tfac':tfac}

def timeSeries(inputArgs):

	for fNo in range(1,inputArgs.Nfiles+1,1):
		if os.path.isfile(inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle'):
			print(inputArgs.dPath+inputArgs.caseName+'data3D'+str(fNo).zfill(5)+'.pickle'+ " exists")
		else:
			fname=inputArgs.dPath+"pts"+inputArgs.caseName+"0.f"+str(fNo).zfill(5)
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


def plot2D(inputParams):

	figDimen = np.array([12,9])

	DPI = 500
	textFontSize = 28
	gcaFontSize = 24
	fig = plt.figure(0,figsize=(figDimen[0],figDimen[1]))
	ax = plt.axes()
	Names  = {'FileName':inputParams.Fname}


	if inputParams.axScale=='xlog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)	
		plt.xscale('log')	
	elif inputParams.axScale=='ylog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)	
		plt.yscale('log')		
	elif inputParams.axScale=='loglog':
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,linewidth=inputParams.Lwdth)
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		plt.yscale('log')
		plt.xscale('log')
	else:
		plt.plot(inputParams.x,inputParams.y,inputParams.Lstyle,linewidth=inputParams.Lwdth)	
		if inputParams.varAx=='x':
			plt.fill_betweenx(inputParams.y,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)
		elif inputParams.varAx=='y':
			plt.fill_between(inputParams.x,inputParams.lowLim,inputParams.upLim,color='k',alpha=0.8)


	if inputParams.ylbl==r'$\overline{U}^+$':
		ulinP = (inputParams.x[inputParams.x<15])
		ulogP = (1/0.384)*np.log(inputParams.x[np.where((inputParams.x>30)&(inputParams.x<200))])+5.2
		plt.semilogx(ulinP,ulinP,color='red',linestyle='dashdot',linewidth=inputParams.Lwdth-0.8)
		plt.semilogx(inputParams.x[np.where((inputParams.x>30)&(inputParams.x<200))],ulogP,color='red',linestyle='dashdot',linewidth=inputParams.Lwdth-0.8)

	plt.grid(True,which='both',linewidth=1)
	plt.setp(ax.get_xticklabels(),fontsize=gcaFontSize)	
	plt.setp(ax.get_yticklabels(),fontsize=gcaFontSize)
	plt.ylim(ymin=(inputParams.ylim)[0],ymax=(inputParams.ylim)[1])
	plt.xlim(xmin=(inputParams.xlim)[0],xmax=(inputParams.xlim)[1])
	ax.set_xlabel(inputParams.xlbl,fontsize=textFontSize)
	ax.set_ylabel(inputParams.ylbl,fontsize=textFontSize)
	plt.tight_layout()
	plt.savefig(Names['FileName'],dpi=DPI)
	print("Saving file name :" + Names['FileName'])
	plt.close()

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