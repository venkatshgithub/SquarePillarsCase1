####################################################################
# Writes the coordinates (x,y) of a set of interpolating grid points
#   Input: `./inputs_phill_pp.in`
#   Output: `./DATA/int_pos`
####################################################################
#
import sys
sys.path.append('./modules/')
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

def write_int_pos(fpath,fname,wdsize,emode,data):
    """ write point positions to the file"""
    # open file
    outfile = open(fpath+fname, 'wb')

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


    
if __name__ == "__main__":
    # initialise variables
    fpath = './DATA/'
    fname = 'int_pos'
    wdsize = 8
    # little endian
    emode = '<'
    # big endian
    #emode = '<'

    # post-processing parameters

    #Lx = 8.0
    #Ly = 2.0
    #wbyk = 8
    #k = 0.1
    #npvrt = 540
    #npwall = 1080  #number of interpolating points on the lower wall
    #xpvrt = np.array([1.2,3.2,4.8,6.0])  #streamwise locations at which profiles are extracted


    params=read_pp_inputs('./inputs_roughEle.in')
    Lx = params['Lx']
    Ly = params['Ly']
    wbyk = params['wbyk']
    k = params['k']

    leps = 0.001
    betay = 2.5

    # vertical lines
    # number of points in a line
    npvrt = params['npvrt']
    # horisontal line positions
    xpvrt = params['xpvrt']
    # line number
    nlvrt = xpvrt.size
     # set of points along bottom wall
    npwall = params['npwall']

    # allocate space
    ldim = 2
    npoints = npvrt*nlvrt + npwall
    data = pset(ldim,npoints)
    print('Allocated {0} points'.format(npoints))

    # initialise point positions
    lpos = np.zeros(data.ldim)

    # start counting points
    npoints = 0
    # vertical lines
    # scaled point distribution
    ptdst = np.linspace(0.0,1.0,npvrt)
    ymax=Ly
    # max vertical line position
    for il in range(nlvrt):
        # min vertical line position
        ymin = squareRough(xpvrt[il],Lx,Ly,k,wbyk) 
        # x coordinate
        lpos[0] = xpvrt[il]
        for jl in range(npvrt):
            lpos[1] = ymin+0.5*(ymax-ymin)*(1-np.tanh(betay*(1-2*ptdst[jl]))/np.tanh(betay)) #implemented based on the IITK CFD grid stretching
            set_pnt_pos(data,npoints,lpos)
            npoints = npoints +1

    # set of points along top wall
    #lpos[1] = 2.0
    ptdst = np.linspace(0+leps,Lx-leps,npwall)
    for il in range(npwall):
        lpos[1] = squareRough(ptdst[il],Lx,Ly,k,wbyk) 
        lpos[0] = ptdst[il]
        set_pnt_pos(data,npoints,lpos)
        npoints = npoints +1
    set_trace()
    # write points to the file
    write_int_pos(fpath,fname,wdsize,emode,data)
