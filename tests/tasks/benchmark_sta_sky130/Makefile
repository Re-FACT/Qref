# 
# Qref run Makefile
# =================
# Include the common setting and variables
include ../../common/qref_run_makefile_head.inc 
# All the targets below is visible through 'make help'

unzip_netlist:
# Uncompress netlist for synthesis
	tar -zxvf netlist.tar.gz

generate_report_benchmark_timing_script_only: unzip_netlist
# Generate the input files required by PTPX flow. Users need to run STA manually for benchmark_timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_benchmark_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing.log

generate_benchmark_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing_summary.log --parse_report_only

clean:
# Remove all the previous run
	rm -rf _qref* reports/*

# All of your targets should be declared before the tail is included
# Include the common setting and variables
include ../../common/qref_run_makefile_tail.inc 
