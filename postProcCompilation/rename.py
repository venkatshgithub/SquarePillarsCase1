import os
import numpy as np
import shutil


prevPath = "/lustre/iwst/iwst087h/finfin/restart8/"
newPath  = "/lustre/iwst/iwst087h/finfin/postProcAll8840/DATA/"
num_files=30
Nadjstd=42


symLnk = True
mvFile = False
copFile = False


if symLnk:
    for fNo in range(1,num_files+1,1):
        fileOld="stsrestart80.f"+str(fNo).zfill(5)
        fileNew="stspostProcAll88400.f"+str(fNo+Nadjstd).zfill(5)

        if os.path.isfile(prevPath+fileOld):
            os.symlink(prevPath+fileOld,newPath+fileNew)
            print('created sym link '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")

        fileOld="c2Drestart80.f"+str(fNo).zfill(5)
        fileNew="c2DpostProcAll88400.f"+str(fNo+Nadjstd).zfill(5)
        if os.path.isfile(prevPath+fileOld):
            os.symlink(prevPath+fileOld,newPath+fileNew)
            print('created sym link '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")

if copFile:
    for fNo in range(1,num_files+1,1):
        fileOld="stsrestart30.f"+str(fNo).zfill(5)
        fileNew="stspostProc0.f"+str(fNo).zfill(5)
        if os.path.isfile(prevPath+fileOld):
            shutil.copy(prevPath+fileOld,newPath+fileNew)
            print('copied file '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")

        fileOld="c2Drestart30.f"+str(fNo).zfill(5)
        fileNew="c2DpostProc0.f"+str(fNo).zfill(5)
        if os.path.isfile(prevPath+fileOld):
            shutil.copy(prevPath+fileOld,newPath+fileNew)
            print('copied file '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")


if mvFile:
    for fNo in range(1,num_files+1,1):
        fileOld="stsrestart30.f"+str(fNo).zfill(5)
        fileNew="stspostProc0.f"+str(fNo).zfill(5)
        if os.path.isfile(prevPath+fileOld):
            shutil.move(prevPath+fileOld,newPath+fileNew)
            print('changed file name '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")

        fileOld="c2Drestart30.f"+str(fNo).zfill(5)
        fileNew="c2DpostProc0.f"+str(fNo).zfill(5)
        if os.path.isfile(prevPath+fileOld):
            shutil.move(prevPath+fileOld,newPath+fileNew)
            print('changed file name '+prevPath+fileOld+' to '+newPath+fileNew+"\n")
        else:
            print(prevPath+fileOld+" does not exist")
