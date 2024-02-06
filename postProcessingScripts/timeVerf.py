import numpy as np
from pymech.neksuite import readnek
from pdb import set_trace

Tsamp = 9

path="/home/woody/iwst/iwst087h/case1AMR/restart1/restart1/postProc/DATA/"

for tsamp in range(1,Tsamp+1):
	file="stspostProc0.f"+str(tsamp).zfill(5)
	print(path+file)
	data=readnek(path+file)
	print(data.time)
