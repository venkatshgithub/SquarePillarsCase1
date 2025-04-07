###################################################################################
# A set of plotters for post-processing the 2D statsitics of the periodic hill case
###################################################################################
# Saleh Rezaeiravesh, salehr@kth.se
#----------------------------------------------------------------------------------

import sys
import numpy as np
import matplotlib.pyplot as plt
sys.path.append("./")
from _interface import read_pp_inputs
from writer_int_pos import squareRough

def phill_walls():
    """
    Coordinates of a set of points on the top and bottom walls of the phill
    (for plotting the walls)
    """
    #Read post-processing input parameters
    params=read_pp_inputs('../inputs_roughEle.in')
    Lx = params['Lx']
    Ly = params['Ly']
    wbyk = params['wbyk']
    k = params['k']
    xWall=np.linspace(0,Lx,1080)
    yBotWall=squareRough(xWall,Lx,Ly,k,wbyk)
    yTopWall=np.ones_like(xWall)*Ly
    return xWall,yBotWall,yTopWall

def profiles_xpvrt(dbProfs,qoiName,zoomFactor=1.):
    """
    Plot the profiles of different time-averaged quantities at 'xpvrt' streamwise locations.
    Each profile covers the distance between the two walls.

    Args:
       `dbProfs`: dictionary of the post-processed statistics
       `qoiName`: key of the quantity whose profile is plotted
       `zoomFactor`: float, factor by which the profiles are magnified for better visibility
    """
    #check if the qoiName is valid
    if qoiName not in dbProfs.keys():
       print('Available Quantities:',dbProfs.keys())
       raise KeyError("%s is not a valid quantity!" %qoiName) 

    nx=dbProfs['x'].shape[0]  #number of streamwise locations at which profiles are extracted
    
    #plot
    plt.figure(figsize=(12,5))
    for i in range(nx):
        plt.plot(dbProfs['x'][i,:]+zoomFactor*dbProfs[qoiName][i,:],dbProfs['y'][i,:])
        plt.plot(dbProfs['x'][i,:],dbProfs['y'][i,:],'--k',alpha=0.2)

    xWall,yBotWall,yTopWall=phill_walls()
    plt.plot(xWall,yBotWall,'-k',lw=3)
    plt.plot(xWall,yTopWall,'-k',lw=3)
    plt.xlabel(r'$x/h$',fontsize=17)
    plt.ylabel(r'$y/h$',fontsize=17)
    if zoomFactor==1:
       plt.title('Profiles of %s' %qoiName,fontsize=15)
    else:   
       plt.title('Profiles of %s multiplied by %g' %(qoiName,zoomFactor),fontsize=15)

    #Read post-processing input parameters
    params=read_pp_inputs('../inputs_roughEle.in')
    xticks_=np.arange(0,int(params['Lx'])+1)
#    xticks_=params['xpvrt']
#    plt.xticks(ticks=xticks_,fontsize=16)
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.show()

def profiles_wall(dbWall,qoiName,zoomFactor=1.):
    """
    Plot the profiles of different time-averaged quantities at 'npwall' points adjacent 
    to a part of the lower wall.

    Args:
       `dbWall`: dictionary of the post-processed statistics
       `qoiName`: key of the quantity whose profile is plotted
       `zoomFactor`: float, factor by which the profiles are magnified for better visibility
    """
    #check if the qoiName is valid
    if qoiName not in dbWall.keys():
       print('Available Quantities:',dbWall.keys())
       raise KeyError("%s is not a valid quantity!" %qoiName)

    #plot
    plt.figure(figsize=(12,5))
    plt.plot(dbWall['x'],dbWall[qoiName])
    xWall,yBotWall,yTopWall=phill_walls()
    plt.plot(xWall,-50+50*yBotWall,'-k',lw=3)
    plt.xlabel('x',fontsize=16)
    plt.ylabel(qoiName,fontsize=16)
    plt.title('Data at y=%g' %dbWall['y'][0])
    plt.xticks(fontsize=16)
    plt.yticks(fontsize=16)
    plt.grid(alpha=0.3)
    plt.show()
