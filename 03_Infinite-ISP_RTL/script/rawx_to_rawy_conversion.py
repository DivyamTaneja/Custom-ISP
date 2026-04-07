import numpy as np
import os

# This script converts an X-bit RAW image to a Y-bit RAW image

NAME = 'Indoor1'
WIDTH = 2592
HEIGHT = 1536
INPUT_BITS = 10
BAYER = 'GRBG'

INPUT_PATH = './'
OUTPUT_BITS = 8

IN_FILE_NAME = NAME + '_' + str(WIDTH) + 'x' + str(HEIGHT) + '_' + str(INPUT_BITS) + 'bit_' + BAYER +'.raw'
OUT_FILE_NAME = NAME + '_' + str(WIDTH) + 'x' + str(HEIGHT) + '_' + str(OUTPUT_BITS) + 'bit_' + BAYER +'.raw'

# Reading the Input file
frd = open(INPUT_PATH + IN_FILE_NAME, "rb")
if INPUT_BITS <= 8:
	arr = np.fromfile(frd, dtype=np.uint8)
else:
	arr = np.fromfile(frd, dtype=np.uint16)
frd.close()

arr.dtype = np.uint16

# If output bits are less than input bits then divide the array by 2^(INPUT_BITS-OUTPUT_BITS)
# else, multiply the array by 2^(OUTPUT_BITS-INPUT_BITS)
if INPUT_BITS >= OUTPUT_BITS:
	arr = arr / (2**(INPUT_BITS-OUTPUT_BITS))
else:
	arr = arr * (2**(OUTPUT_BITS-INPUT_BITS))

# Writing to the output file
fwr = open(INPUT_PATH + OUT_FILE_NAME, "wb")

# If OUTPUT_BITS are less than or equal to 8 then store it as unit8
# Otherwise, store it as uint16
if OUTPUT_BITS <= 8:
	fwr.write(arr.astype("uint8"))
else:
	fwr.write(arr.astype("uint16"))
	
fwr.close()

print("Done")
