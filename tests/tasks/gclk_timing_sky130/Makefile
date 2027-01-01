# 
# Qref run Makefile
# =================
# Include the common setting and variables
include ../../common/qref_run_makefile_head.inc 
# All the targets below is visible through 'make help'

generate_report_gclk_timing_script_only:
# Generate the input files required by PTPX flow. Users need to run STA manually for gclk_timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_gclk_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_gclk_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_gclk_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_gclk_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_gclk_timing.log

generate_gclk_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_gclk_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_gclk_timing_summary.log --parse_report_only

generate_report_grst_timing_script_only:
# Generate the input files required by PTPX flow. Users need to run STA manually for grst_timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_grst_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_grst_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_grst_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_grst_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_grst_timing.log

generate_grst_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_grst_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_grst_timing_summary.log --parse_report_only

clean:
# Remove all the previous run
	rm -rf _qref* reports/*

# All of your targets should be declared before the tail is included
# Include the common setting and variables
include ../../common/qref_run_makefile_tail.inc 
