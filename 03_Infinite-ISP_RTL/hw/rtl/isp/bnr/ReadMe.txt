BNR is a complex module. 
BNR is a 2 step algorithm, 
  1. green interpolation  
  2. joint bilateral filter 
Hence, isp_bnr.v also houses two modules, isp_greenInterp.v and isp_jbf.v

Green interpolation was verified first before connecting it to the JBF module.
To verify green interpolation module first, we have to make a few changes in isp_bnr.v module.
isp_bnr - For Green Interpolation only.v is provided for this purpose

The code contains DEBUG parameters which can be used in debugging for a much smaller patch than the normal image.
When enablend in isp_jbf.v, DUBUG options can be used to capture the 9x9 input windows to the JBF 
The input windows obtained from the DEBUG need to be processed first by window_extraction.py script.
The script saves a .npy file that contains 9x9 inputs of guide channel as g and raw channel as r
With the help of the waveform window, we should locate the input window that is causing the error and find its number n(a counter is being used in debugging for this).
Use this number n to get the window in python and then we can manully pass the window to the compuation core of the python implementatun to see that output.


s_kern5x5 and s_kern9x9 are the spatial kernels.
color_curve_x and color_curve_y are quantization levels of range kernel, they are used in tb_isp_top.v as parameters to the BNR modules
the parameters are generated in a text file by the quantized implementation script of BNR

Fast BNR verification is the notebook to verify fast implementation 