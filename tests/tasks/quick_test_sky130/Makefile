# 
# Qref run Makefile
# =================
# Include the common setting and variables
include ../../common/qref_run_makefile_head.inc 
# All the targets below is visible through 'make help'

unzip_netlist:
# Uncompress netlist for synthesis
	tar -zxvf netlist.tar.gz

generate_report_timing_script_only: unzip_netlist
# Generate the input files required by PTPX flow. Users need to run STA manually for timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_timing.log

generate_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_timing_summary.log --parse_report_only

generate_report_benchmark_timing_script_only: unzip_netlist
# Generate the input files required by PTPX flow. Users need to run STA manually for benchmark_timing analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_benchmark_timing: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing.log

generate_benchmark_timing_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_benchmark_timing_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_benchmark_timing_summary.log --parse_report_only

generate_report_leakage_script_only: unzip_netlist
# Generate the input files required by PTPX flow. Users need to run STA manually for leakage analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_leakage_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_leakage_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_leakage: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_leakage_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_leakage.log

generate_leakage_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_leakage_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_leakage_summary.log --parse_report_only

generate_report_config_power_script_only: unzip_netlist
# Generate the input files required by PTPX flow. Users need to run STA manually for config_power analysis
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_config_power_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_config_power_generate_script_only.log ${OTHER_OPTIONS} --log_mode file

report_fpga_config_power: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_config_power_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_config_power.log

generate_config_power_summary: 
# Report the power of an FPGA by running PTPX
	${PYTHON_EXEC} ../../../scripts/run_qref_task.py --config ./config/qref_config_power_task.yaml --tool_config ${TOOL_CONFIG_DIR}/sta_tool_config.yml --pdk_config ${PDK_CONFIG_DIR}/sky130_hd_constants.xml --root_directory ${PROJ_HOME} --qref_rundir ${QREF_RUN_DIR}  --jobs ${NUM_JOBS} --log_file ${QREF_LOG_DIR}/qref_report_config_power_summary.log --parse_report_only

clean:
# Remove all the previous run
	rm -rf _qref* reports/*

# All of your targets should be declared before the tail is included
# Include the common setting and variables
include ../../common/qref_run_makefile_tail.inc 
