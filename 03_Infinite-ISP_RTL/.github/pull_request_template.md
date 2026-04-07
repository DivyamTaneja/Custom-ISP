## Pull request checklist:
- [ ] Copied ISP block .v design file/files from FPGA project directory '/fpga/vivado/isp_rtl/isp_rtl.srcs/sources_1/new/' to RTL directory '/hw/rtl/ispblock'
- [ ] Placed any helper script and files (if required) in RTL directory '/hw/rtl/ispblock'
- [ ] Placed updated python scripts and testbenches in RTL directory '/sim/py_scripts' and '/sim/tb' respectively
- [ ] Verified ISP block using a synthetic TV
- [ ] Verified ISP block in simulation using automation script with TV set from 10-bit RGGB raw image(s)
- [ ] Verified ISP block in simulation using automation script with TV set from 10-bit GRBG raw image(s)
- [ ] Verified ISP block in simulation using full-pipeline automation script with TV set from 10-bit GRBG raw image(s)

### FPGA Verification
Verified ISP block in Burst Capture Pairs Verification via:
- [ ] RTL simulation
- [ ] direct comparison with Reference Model

Verified ISP block in FPGA Snapshot Verification via:
- [ ] RTL simulation
- [ ] direct comparison with Reference Model
