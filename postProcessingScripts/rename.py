import os
import numpy as np
import shutil


prevPath = "/home/woody/iwst/iwst087h/case1AMR/restart1/restart1/postProc/DATA/"
newPath  = "/home/woody/iwst/iwst087h/case1AMR/restart1/restart1/postProc/DATA/"
num_files=9

for fNo in range(1,num_files+1,1):
    fileOld="stsrestart10.f"+str(fNo).zfill(5)
    fileNew="stspostProc0.f"+str(fNo).zfill(5)
    if os.path.isfile(prevPath+fileOld):
        shutil.move(prevPath+fileOld,newPath+fileNew)
        print('changed file name '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
    else:
        print(prevPath+fileOld+" does not exist")

    fileOld="c2Drestart10.f"+str(fNo).zfill(5)
    fileNew="c2DpostProc0.f"+str(fNo).zfill(5)
    if os.path.isfile(prevPath+fileOld):
        shutil.move(prevPath+fileOld,newPath+fileNew)
        print('changed file name '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
    else:
        print(prevPath+fileOld+" does not exist")
