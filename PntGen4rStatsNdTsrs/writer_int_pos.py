# Example script for reading int_fld data
# Kept similar to pymech
import sys
sys.path.append('./pp_Python/modules/')
import struct
import matplotlib.pyplot as plt
from _interface import dbMaker,read_pp_inputs
from pdb import set_trace
import numpy as np

class point:
    """class defining point variables"""

    def __init__(self,ldim):
        self.pos = np.zeros((ldim))

class pset:
    """class containing data of the point collection"""

    def __init__(self,ldim,npoints):
        self.ldim = ldim
        self.npoints = npoints
        self.pset = [point(ldim) for il in range(npoints)]


def set_pnt_pos(data,il,lpos):
    """set position of the single point"""
    lptn = data.pset[il]
    data_pos = getattr(lptn,'pos')
    for jl in range(data.ldim):
            data_pos[jl] =  lpos[jl]

def get_TimSrsDistr(xloc,block,npvrt,block_limits,Lx,Ly,k,wbyk):
    # this functions the whole distribution of y at a given x location

    ptdst = np.linspace(0.0,1.0,npvrt)
    ymax=Ly  # max vertical line position

    ymin = squareRough(xloc,Lx,Ly,k,wbyk)

    ydistTot = np.zeros_like(ptdst)
    for jl in range(npvrt):
        ydistTot[jl] = ymin+0.5*(ymax-ymin)*(1-np.tanh(betay*(1-2*ptdst[jl]))/np.tanh(betay)) #implemented based on the IITK CFD grid stretching

    if block=="lower":

        upIndx = np.abs(ydistTot-block_limits[-1]).argmin()
        ydist = ydistTot[:upIndx+1]

    elif block=="upper":

        lowIndx = np.abs(ydistTot-block_limits[0]).argmin()

        ydist = ydistTot[lowIndx:]
    else:
        ydist=ydistTot

    return ydist


def squareRough(x,Lx,Ly,k,wbyk):

    wdt = k*wbyk
    Np = Lx/wdt

    leps = 0.01
    ymax = Ly

    Spoint = 0.5*(Lx-(wdt*(Np-1)))-0.5*k;

    roughEleCent = np.arange(Spoint+0.5*k,Lx-Spoint+0.5*k,wdt)

    if np.isscalar(x):
        OnEleCheck = np.abs(roughEleCent-x)
        if np.any(OnEleCheck<=k):
            yp = k
        else:
            yp = 0
    else:  #if x is a numpy array
        yp=np.zeros_like(x)
        for i in range(len(yp)):
            OnEleCheck = np.abs(roughEleCent-x[i])
            if np.any(OnEleCheck<=k):
                yp[i] = k
            else:
                yp[i] = 0    
    return yp

def write_int_pos(fname,wdsize,emode,data):
    """ write point positions to the file"""
    # open file
    outfile = open(fname, 'wb')

    # word size
    if (wdsize == 4):
        realtype = 'f'
    elif (wdsize == 8):
        realtype = 'd'

    # header
    header = '#iv1 %1i %1i %10i ' %(wdsize,data.ldim,data.npoints)
    header = header.ljust(32)
    outfile.write(header.encode('utf-8'))

    # write tag (to specify endianness)
    #etagb = struct.pack(emode+'f', 6.54321)
    #outfile.write(etagb)
    outfile.write(struct.pack(emode+'f', 6.54321))

    #write point positions
    for il in range(data.npoints):
        lptn = data.pset[il]
        data_pos = getattr(lptn,'pos')
        outfile.write(struct.pack(emode+data.ldim*realtype, *data_pos))

    
if __name__ == "__main__":
    # initialise variables
    fname = 'int_pos'
    wdsize = 8
    # little endian
    emode = '<'
    # big endian
    #emode = '<'

    # domain parameters
    params=read_pp_inputs('./inputs_roughEleSpectrapaper.in')
    Lx = params['Lx']
    Ly = params['Ly']
    Lz = params['Lz']
    wbyk = params['wbyk']
    k = params['k']

    # case parameters 
    blockType = "lower" # "lower" or "upper" or "None"
    block_limits = [0,0.56] # list of lower/upper block limits otherwise [0,2] for total


    leps = 0.001
    betay = 2.5

    # vertical lines
    # number of points in a line
    npvrt = int(params['yprt'])
    # horisontal line positions
    xpvrt = params['xpvrt']
    npzrt = int(params['zprt'])
 
    ysize = []

    for il in range(xpvrt.size):
        yPnts = get_TimSrsDistr(xpvrt[il],blockType,npvrt,block_limits,Lx,Ly,k,wbyk)
        ysize.append(np.size(yPnts))
  
    # allocate space
    ldim = 3
    npoints = int(np.max(ysize)*npzrt*xpvrt.size)

    data = pset(ldim,npoints)
    
    print('Allocated {0} points'.format(npoints))

    # initialise point positions
    lpos = np.zeros(data.ldim)

    zpnts = np.linspace(0,Lz,npzrt)

    # scaled point distribution
    ptdst = np.linspace(0.0,1.0,npvrt)
    ymax=Ly  # max vertical line position

    # start counting points
    npoints = 0
    for il in range(xpvrt.size):
        # x coordinate
        lpos[0] = xpvrt[il]
        yPnts = get_TimSrsDistr(xpvrt[il],blockType,npvrt,block_limits,Lx,Ly,k,wbyk)
        for kl in range(npzrt):
            lpos[2] = zpnts[kl]
            for jl in range(np.size(yPnts)):
                lpos[1] = yPnts[jl]
                set_pnt_pos(data,npoints,lpos)
                npoints = npoints +1

    # write points to the file
    write_int_pos(fname,wdsize,emode,data)
