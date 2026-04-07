Design Consideration:
--> "dgain_update" module outputs an index based on the ae_response signal from AE.
--> The index that the dgain_update outputs is independent of manual index and AE module tracks it internally. 
--> As of now, we can either turn on AE or use manual digital gain. Manual gain can't be applied on runtime by cutting off ae_feedback.
--> Similarly ae_feedback can't be turned on once the bitstream is up and running.


Test bench coverage:
--> Test bench checks the condition when AE is on and the dgain index is to be communicated via dgain_update module after input from AE
--> In the above scenario, manual index doesn't play any role.
--> So a sequence of ae_responses can be placed in a text file in the form of one binary string in each line
--> A response can be of 2 bits i.e 00, 01, 10, 11
--> AE response that comes out of AE module can be 00, 01, 11 (0 ,1, -1), so 10 is extra and is handled same as 00
--> The test bench uses an input file 'ae_response_vector.txt' which lists the sequence of AE responses.
--> Place this file in xsim folder of the vivado project.
--> The ae_response sequence can have a varying length, this number is a localparam in the testbench.
--> Note the number of inputs (no. of lines) in the 'ae_response_vector.txt' and copy it into the testbench variable 'NoOfInputs'.`
--> Open the project in Vivado IDE and set the 'tb_isp_dgain_update.v' as the active testbench.
--> Run the simulation.
--> It outputs two files, ae_response_input.bin and ae_feedback.bin. Corresponding values in these file contain ae_response and corresponding ae_feedback(dgain index)
--> Framewise AE Feedback verification script is provided in /hw/rtl/isp/dgain_update/sim/ that prints these values side by side
