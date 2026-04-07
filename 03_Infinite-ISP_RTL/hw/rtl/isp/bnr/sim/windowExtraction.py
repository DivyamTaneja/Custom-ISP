# -*- coding: utf-8 -*-
"""
Created on Sun Mar 26 10:53:37 2023

@author: user3
"""

import numpy as np
import os

# results are saved in the parent directory
os.chdir("..")

filename = 'inputGreenWindows9x9.bin'
print(filename)
with open(filename, 'rb') as f:
    # read the contents of the file into a new array
    green = np.fromfile(f, dtype=np.uint16)

filename = 'inputRawWindows9x9.bin'
print(filename)
with open(filename, 'rb') as f:
    # read the contents of the file into a new array
    raw = np.fromfile(f, dtype=np.uint16)
    
raw_inp = []
green_inp = []
for i in range(0,len(raw) - 80,81):
    raw_inp.append(raw[i:i+81])
    green_inp.append(green[i:i+81])

raw_inp = np.array(raw_inp)
green_inp = np.array(green_inp)

raw_inp = raw_inp.reshape((raw_inp.shape[0],9,9))
green_inp = green_inp.reshape((green_inp.shape[0],9,9))

np.savez('BNRinput9x9.npz', g = green_inp, r=raw_inp)    