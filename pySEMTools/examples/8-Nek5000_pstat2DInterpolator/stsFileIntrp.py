'''
This script uses pySEMTools developed by Adalberto to interpolate on the specified interpolation points given in IntrpGenFunction which is specific to you.

This is to read sts......f00001 and sts......f00002 of Nek5000 postprocessing files which contain mean (44) and (69) derivative fields of 2D SEM mesh.

--Venkatesh Pulletikurthi
'''
import sys
import os
import numpy as np
import matplotlib.pyplot as plt
sys.path.append("/home/hpc/iwst/iwst087h/pySEMTools/pySEMTools/")       #path to Adalberto's tools stored in home directory, use full path as python does not like relative and shell variables
import pickle
from mpi4py import MPI #equivalent to the use of MPI_init() in C
from pysemtools.postprocessing.statistics.fld_stats import generate_augmented_field
from pysemtools.datatypes.msh import Mesh
from pysemtools.datatypes.field import FieldRegistry
from pysemtools.datatypes.coef import Coef
from pysemtools.io.ppymech.neksuite import pynekread, pynekwrite
from pysemtools.datatypes.utils import extrude_2d_sem_mesh
# Import helper functions
import pysemtools.interpolation.utils as interp_utils
import pysemtools.interpolation.pointclouds as pcs
# Interpolate the interpolation module
from pysemtools.interpolation.probes import Probes

#for debugging runTime on terminal, works for one processor with executiong command "python3 filename.py" but "mpirun -np 1 python3 filename.py" is not pleasant
from pdb import set_trace

# Get mpi info
comm = MPI.COMM_WORLD



# This function should be adjusted to your case, my case is a channel with square bars of k=0.1 heigth, length = 8h and height=h, bars are placed w/k=8, w is the spacing between bars
# you can give your required stencil (desired interpolation points) here, this is an example for a 1D line at the wall.
def IntrpGenFunction(*args,**kwargs):
    Lx = 8.0 
    Ly = 2.0
    k  = 0.1 
    wbyk = 8

    Nibwn = 14*8 #num ele * lx1  , counted the sem mesh elements and specified the polynomial order in between square bars
    NonTp = 4*8   #num ele *lx1, on the top of the bars, same procedure "

    x1D, y1D, z1D = squareRough(Lx,Ly,k,wbyk,Nibwn,NonTp)       #calls the squareRough function to adjust the wall points to be on the bars.

    # Generate a 3D mesh
    #X, Y, Z = np.meshgrid(x1D, y1D, z1D, indexing='ij')         #you do not need mesh grid if you need a 1D line

    return x1D, y1D, z1D

def squareRough(Lx,Ly,k,wbyk,Nibwn,NonTp):

    wdt = k*wbyk        #finds the width 
    Np = Lx/wdt         #number of bars

    leps = 0.01
    ymax = Ly

    Spoint = 0.5*(Lx-(wdt*(Np-1)))-0.5*k;  #determines the starting point of first square bar

    roughEleCent = np.arange(Spoint+0.5*k,Lx-Spoint+0.5*k,wdt)      #finds the array of centers of square bars


    #operation will be done using lists and appends the array points as list
    x = []
    y = []
    z = []
    
    for pNo in range(int(Np)):

        if pNo == 0: #for first bar as it has half 'w' before
            xBfr=np.linspace(roughEleCent[pNo]-wdt*0.5,roughEleCent[pNo]-k*0.5,num=int(Nibwn*0.5),endpoint=True)
            xTp = np.linspace(roughEleCent[pNo]-k*0.5,roughEleCent[pNo]+k*0.5,num=NonTp,endpoint=True)
            x.append(xBfr)
            x.append(xTp)
        elif pNo == Np-1: #for last bar as it has half 'w' after
            xBfr = np.linspace(roughEleCent[pNo-1]+k*0.5,roughEleCent[pNo]-k*0.5,num=Nibwn,endpoint=True)
            xAftr = np.linspace(roughEleCent[pNo]+k*0.5,roughEleCent[pNo]+wdt*0.5,num=int(Nibwn*0.5),endpoint=True)
            xTp = np.linspace(roughEleCent[pNo]-k*0.5,roughEleCent[pNo]+k*0.5,num=NonTp,endpoint=True)
            x.append(xBfr)
            x.append(xTp)
            x.append(xAftr)
        else:       #otherwise it just finds top and before, for entire "w"
            xBfr = np.linspace(roughEleCent[pNo-1]+k*0.5,roughEleCent[pNo]-k*0.5,num=Nibwn,endpoint=True)
            xTp = np.linspace(roughEleCent[pNo]-k*0.5,roughEleCent[pNo]+k*0.5,num=NonTp,endpoint=True)
            x.append(xBfr)
            x.append(xTp)

    x=np.concatenate(x)     #arranges into single array
    y=np.zeros_like(x)      # y is zero
    z=np.zeros_like(x)                    # z is zero

    # this is where it adjusts the y location to be on bars as per x location o
    for xNo in range(np.size(x)):
        onEleCheck = np.abs(roughEleCent-x[xNo])
        if np.any(onEleCheck<k*0.5):
            y[xNo] = k
        else:
            y[xNo] = 0  

    return x,y,z



#Data read
flddataPath = "/lustre/iwst/iwst087h/case1PRfnd/postProcAll3171/"   #give the data path
dataFiles =["stspostProcAll31710.f00001","stspostProcAll31710.f00002"] #list the files in array, the base Adalberto's code overwrites it, so, removed the str(basename.zfill(5)) to create h5 files as per dataFiles names


for fname in dataFiles:
    
    msh = Mesh(comm, create_connectivity=True)
    fld = FieldRegistry(comm)
    pynekread(flddataPath+"/"+fname, comm, data_dtype=np.double, msh=msh, fld=fld)
    coef = Coef(msh, comm, get_area=False)

    # Extrude the 2D mesh to 3D as pySEM interpolation works with only 3D meshes
    msh3d, fld3d = extrude_2d_sem_mesh(comm, lz = msh.lx, msh = msh, fld = fld)

    if comm.Get_rank() == 0 :

        X, Y, Z = IntrpGenFunction()    #gives flattened points

        # Array the points as a list of probes --changed the old code which uses loops as the numpy operations can be used, the Probes class requires desired interpolation points as [npoints,3] for 3D grid.
        xyz = interp_utils.transform_from_array_to_list([X, Y, Z])   

    else:

        xyz = None  #ensures that rank=0 takes care of the mpi point distribution


    # Interpolate the interpolation module  ----changed the extension to .csv if you want csv otherwise, hdf5 is prefered

    probes = Probes(comm, output_fname=flddataPath+fname.split(".")[0]+"_"+fname.split(".")[-1]+".hdf5",probes = xyz, msh = msh3d, point_interpolator_type='multiple_point_legendre_numpy', max_pts=256, find_points_comm_pattern='point_to_point')


    field_list = [fld3d.registry[key] for key in fld3d.registry.keys()] 
    field_names = [key for key in fld3d.registry.keys()]


    # Interpolate from a field list
    probes.interpolate_from_field_list(0, field_list, comm, write_data=True, field_names=field_names)






