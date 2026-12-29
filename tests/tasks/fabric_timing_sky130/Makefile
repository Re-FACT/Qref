# 
# Qref run Makefile
# =================
# Include the common setting and variables
include ../../common/qref_run_makefile_head.inc 
# All the targets below is visible through 'make help'

generate_report_io_timing_script_only:
# Generate the input files required by PTPX flow. Users need to run STA manually for timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_io_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_io_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_io_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_io_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_io_timing.log

generate_io_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_io_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_io_timing_summary.log --parse_report_only

generate_report_cb_timing_script_only:
# Generate the input files required by PTPX flow. Users need to run STA manually for timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_cb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_cb_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_cb_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_cb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_cb_timing.log

generate_cb_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_cb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_cb_timing_summary.log --parse_report_only

generate_report_sb_timing_script_only:
# Generate the input files required by PTPX flow. Users need to run STA manually for timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_sb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_sb_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_sb_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_sb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_sb_timing.log

generate_sb_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_sb_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_sb_timing_summary.log --parse_report_only

clean:
# Remove all the previous run
	rm -rf _qref* reports/*

# All of your targets should be declared before the tail is included
# Include the common setting and variables
include ../../common/qref_run_makefile_tail.inc 
