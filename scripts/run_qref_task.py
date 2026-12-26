#####################################################################
# A script to run a PrimeTime PX with a given task configuration
#####################################################################
import os
from os.path import dirname, abspath
import glob
import argparse
import logging
import re
import sys
import time
from datetime import timedelta
from datetime import datetime
from xml.dom import minidom
from pathlib import Path
import qref_tool_manager
import qref_tcl_writer
import qref_task_manager
import qref_device_manager
import qref_job_manager
import qref_report_manager
import qref_sdc_manager

#####################################################################
# Error codes
#####################################################################
error_codes = {"SUCCESS": 0, "ERROR": 1, "FILE_ERROR": 2}

# Constants
BITSTREAM_SDC_FNAME = "bitstream.sdc"
FPGA_NETLIST_TOP_MODULE = "fpga_top"
NETLIST_NAME_TO_TRIM = "_icv_in_design"
OPTION_NETLIST_TYPE_FROM_CONFIG = "__default__"

space_limit = 80  # Maximum space tuned for the screen width

#####################################################################
# Initialize logger
#####################################################################
def setup_logging(log_file=None, log_mode="both"):
    handlers = []

    # Terminal output
    if not log_file or log_mode == "both":
        handlers.append(logging.StreamHandler(sys.stdout))

    # File output
    if log_file:
        log_path = Path(log_file)
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            handlers.append(logging.FileHandler(log_path, mode="w"))
        except OSError as e:
            print(f"Failed to create log file '{log_path}': {e}", file=sys.stderr)
            sys.exit(error_codes["FILE_ERROR"])
        handlers.append(logging.FileHandler(log_file, mode="w"))

    logging.basicConfig(
        level=logging.INFO, format="[%(levelname)s] %(message)s", handlers=handlers, force=True
    )

#####################################################################
# Generate the tcl script for a QREF task
def generate_qref_runtime_fpath(tcldir, fname):
    return os.path.join(os.path.abspath(tcldir), fname)

#####################################################################
# Generate the common parts of tcl script for a QREF task which can fit multiple purpose:
# - load design
# - load pdk
#####################################################################
def generate_qref_tcl_common_part(
    tcl_writer, task_mgr, device_mgr, use_custom_pdk, rootdir, top_module_name, no_spef
):
    num_errors = 0
    config_root = os.getcwd()

    # Add db one by one
    selected_corner = task_mgr.corner()
    sclib_corner = device_mgr.sclib_corner(selected_corner)
    db_root = task_mgr.db_root()
    if use_custom_pdk:
        db_root = ""
    for sc_lib in device_mgr.standard_cell_libs(db_root, sclib_corner, config_root):
        tcl_writer.add_db(sc_lib)

    # If there is no db available, skip
    bram_corner = device_mgr.bram_corner(selected_corner)
    bram_lib_fpath = device_mgr.bram_lib(rootdir, bram_corner)
    if bram_lib_fpath:
        tcl_writer.add_db(bram_lib_fpath)

    # Add user defined db
    for ext_db in task_mgr.netlist_link_path():
        tcl_writer.add_db(os.path.abspath(ext_lib))

    # Cache netlist names for spef usage
    nlist_modules = {}

    # Add netlist one by one
    nlist_root_dir = task_mgr.netlist_root()
    logging.info(f"Including netlist files under '{nlist_root_dir}'")
    for src_file_postfix in [".v", ".v.gz"]:
        for root, dirs, files in os.walk(nlist_root_dir, followlinks=True):
            for src_file in files:
                # Skip the files which should be excluded
                if task_mgr.netlist_file_to_exclude(src_file):
                    continue
                # Only focus on specific file types
                if not src_file.endswith(src_file_postfix):
                    continue
                src_file_path = os.path.join(root, src_file)
                # Infer the module name by file name, used to find specific spef file
                nlist_module = src_file.split(".")[0]
                nlist_module = nlist_module.replace(NETLIST_NAME_TO_TRIM, "")
                nlist_modules[nlist_module] = False
                tcl_writer.add_netlist(os.path.abspath(src_file_path))
    logging.info(f"Found and included {len(nlist_modules)} netlist files'")

    # Add spef one by one
    if task_mgr.include_rc_parasitics() and not no_spef:
        spef_root_dir = task_mgr.spef_root()
        logging.info(f"Including RC parasitics files under '{spef_root_dir}'")
        spef_corner_tag = device_mgr.rc_corner(selected_corner)
        logging.info(f"Selected RC corner: '{spef_corner_tag}'")
        # If the design is not the top-level module, we need specific spef to be applied
        spef_filters = []
        if top_module_name != FPGA_NETLIST_TOP_MODULE:
            spef_filters.append(top_module_name + "." + spef_corner_tag + ".spef")
            spef_filters.append(top_module_name + "." + spef_corner_tag + ".spef.gz")
        else:
            spef_filters.append("." + spef_corner_tag + ".spef")
            spef_filters.append("." + spef_corner_tag + ".spef.gz")
        for src_file_postfix in spef_filters:
            for root, dirs, files in os.walk(spef_root_dir, followlinks=True):
                for src_file in files:
                    # Only focus on specific file types
                    if top_module_name != FPGA_NETLIST_TOP_MODULE:
                        if src_file != src_file_postfix:
                            continue
                    else:
                        if not src_file.endswith(src_file_postfix):
                            continue
                    src_file_path = os.path.join(root, src_file)
                    # Get the module name by inferring from the spef file name, only include the spef which already exists in the nelist module list
                    module_name = src_file.split(".")[0]
                    module_name = module_name.replace(NETLIST_NAME_TO_TRIM, "")
                    if module_name in nlist_modules.keys():
                        # For top-level module, we do not need to associate any module
                        if module_name == top_module_name:
                            tcl_writer.add_rc_parasitics(os.path.abspath(src_file_path))
                        else:
                            tcl_writer.add_rc_parasitics(
                                os.path.abspath(src_file_path), module_name
                            )
                        nlist_modules[module_name] = True

    # Throw warnings for any module which has not been associated with spef
    if task_mgr.include_rc_parasitics() and not no_spef:
        if top_module_name == FPGA_NETLIST_TOP_MODULE:
            for module_name in nlist_modules.keys():
                if not nlist_modules[module_name]:
                    logging.warning(
                        f"Netlist module '{module_name}' does not assoicated with any RC paraistics. Please double check if it is intended."
                    )
        else:
            if not nlist_modules[top_module_name]:
                logging.warning(
                    f"Netlist module '{top_module_name}' does not assoicated with any RC paraistics. Please double check if it is intended."
                )

    return num_errors


#####################################################################
# Generate the tcl script for a QREF task for reporting area purpose
#####################################################################
def generate_qref_report_area_tcl_file(
    tclfname, rootdir, task_mgr, device_mgr, use_custom_pdk, task_id, no_spef
):
    # Log runtime
    start_time = time.time()

    num_errors = 0

    logging.info("Writing tcl file '" + str(tcl_fname) + "'...")

    tcl_writer = qref_tcl_writer.QrefTclWriter()
    tcl_writer.set_purpose_report_area()
    tcl_writer.set_time_unit(task_mgr.time_unit())

    num_errors += generate_qref_tcl_common_part(
        tcl_writer,
        task_mgr,
        device_mgr,
        use_custom_pdk,
        rootdir,
        task_mgr.report_area_current_design(task_id),
        no_spef,
    )

    # Specify the design name only for report timing
    tcl_writer.set_design_name(task_mgr.report_area_current_design(task_id))

    # Set report file
    tcl_writer.set_report_area_file(task_mgr.report_area_report_file(task_id))
    tcl_writer.set_remove_time_stamp(task_mgr.report_area_remove_time_stamp(task_id))

    # Output to file
    os.makedirs(os.path.dirname(tcl_fname), exist_ok=True)
    tcl_writer.write(tcl_fname)

    end_time = time.time()
    time_diff = timedelta(seconds=(end_time - start_time))

    time_str = "Write tcl took " + str(time_diff)
    logging.info(time_str)

    return num_errors


#####################################################################
# Generate the tcl script for a QREF task for report timing purpose
#####################################################################
def generate_qref_report_timing_tcl_file(
    tclfname,
    rootdir,
    task_mgr,
    device_mgr,
    use_custom_pdk,
    bitstream_sdc_fname,
    task_id,
    design_id,
    no_spef,
):
    # Log runtime
    start_time = time.time()

    num_errors = 0

    logging.info("Writing tcl file '" + str(tcl_fname) + "'...")

    tcl_writer = qref_tcl_writer.QrefTclWriter()
    tcl_writer.set_purpose_report_timing()
    tcl_writer.set_time_unit(task_mgr.time_unit())

    tcl_writer.add_appvar("timing_report_unconstrained_paths", "true")

    # Only enable aocvm options when specified
    if task_mgr.include_on_chip_variation():
        tcl_writer.add_appvar("timing_aocvm_enable_analysis", "true")
        tcl_writer.add_appvar("timing_aocvm_analysis_mode", "combined_launch_capture_depth")
        tcl_writer.add_appvar("timing_enable_cumulative_incremental_derate", "true")

    # Check number of designs
    dsgn_ids = task_mgr.report_timing_designs(task_id)

    num_errors += generate_qref_tcl_common_part(
        tcl_writer,
        task_mgr,
        device_mgr,
        use_custom_pdk,
        rootdir,
        task_mgr.report_timing_current_design(task_id, design_id),
        no_spef,
    )
    # Add bitstream-related SDC
    if bitstream_sdc_fname:
        tcl_writer.add_sdc(bitstream_sdc_fname)

    # Add sdc
    for sdc_f in task_mgr.report_timing_sdc(task_id):
        tcl_writer.add_sdc(sdc_f)

    # Specify the design name only for report timing
    tcl_writer.set_design_name(task_mgr.report_timing_current_design(task_id, design_id))

    if task_mgr.report_timing_contain_timing_path(task_id):
        # Set report file. There could be multiple report files, each of which is for a design
        tcl_writer.set_report_timing_file(task_mgr.report_timing_report_file(task_id, design_id))
        # Set report timing path information
        tcl_writer.set_report_timing_from_pin(task_mgr.report_timing_from_pin(task_id))
        tcl_writer.set_report_timing_to_pin(task_mgr.report_timing_to_pin(task_id))
        tcl_writer.set_report_timing_from_edge(task_mgr.report_timing_from_edge(task_id))
        tcl_writer.set_report_timing_to_edge(task_mgr.report_timing_to_edge(task_id))
        tcl_writer.set_report_timing_through_pin(task_mgr.report_timing_through_pin(task_id))
        tcl_writer.set_report_timing_max_delay(task_mgr.report_timing_max_delay(task_id))
        tcl_writer.set_report_timing_min_delay(task_mgr.report_timing_min_delay(task_id))
        tcl_writer.set_report_timing_delay_type(task_mgr.report_timing_delay_type(task_id))
        tcl_writer.set_report_timing_clock_group(task_mgr.report_timing_clock_group(task_id))
        tcl_writer.set_report_timing_nworst(task_mgr.report_timing_nworst(task_id))
        tcl_writer.set_report_timing_max_paths(task_mgr.report_timing_max_paths(task_id))
        tcl_writer.set_report_timing_show_details(task_mgr.report_timing_show_details(task_id))

    if task_mgr.report_timing_contain_custom_commands(task_id):
        for cust_cmd_id in task_mgr.report_timing_custom_commands(task_id):
            tcl_writer.add_report_custom_command(
                task_mgr.report_timing_custom_command(task_id, design_id, cust_cmd_id),
                task_mgr.report_timing_custom_command_report(task_id, design_id, cust_cmd_id),
            )

    # Error out if the task mgr has no custom command and timing paths
    if not task_mgr.report_timing_contain_timing_path(
        task_id
    ) and not task_mgr.report_timing_contain_custom_commands(task_id):
        logging.error(
            f"Invalid report timing task '{self.report_timing_task_name(task_id)}' for design '{task_mgr.report_timing_current_design(task_id, design_id)}'. At least one custom command or timing path is required to be defined"
        )
        num_errors += 1

    tcl_writer.set_remove_time_stamp(task_mgr.report_timing_remove_time_stamp(task_id))

    # Decide if we should save the session after report timing is accomplished
    if task_mgr.report_timing_save_session(task_id):
        tcl_writer.set_session_name(task_mgr.report_timing_session_name(task_id))

    # Output to file
    os.makedirs(os.path.dirname(tcl_fname), exist_ok=True)
    tcl_writer.write(tcl_fname)

    end_time = time.time()
    time_diff = timedelta(seconds=(end_time - start_time))

    time_str = "Write tcl took " + str(time_diff)
    logging.info(time_str)

    return num_errors


#####################################################################
# Generate the tcl script for a QREF task for reporting power purpose
#####################################################################
def generate_qref_report_benchmark_timing_tcl_file(
    tclfname,
    rootdir,
    task_mgr,
    device_mgr,
    use_custom_pdk,
    bitstream_sdc_fname,
    sta_task,
    curr_design,
    no_spef,
):
    # Log runtime
    start_time = time.time()

    num_errors = 0

    logging.info("Writing tcl file '" + str(tcl_fname) + "'...")

    tcl_writer = qref_tcl_writer.QrefTclWriter()
    tcl_writer.set_purpose_report_benchmark_timing()
    tcl_writer.set_time_unit(task_mgr.time_unit())
    # Fill data
    tcl_writer.add_appvar("timing_report_unconstrained_paths", "true")

    num_errors += generate_qref_tcl_common_part(
        tcl_writer,
        task_mgr,
        device_mgr,
        use_custom_pdk,
        rootdir,
        task_mgr.report_benchmark_timing_design_name(sta_task, curr_design),
        no_spef,
    )

    # Add user-specified sdc
    for sdc_f in task_mgr.report_benchmark_timing_sdc(sta_task):
        tcl_writer.add_sdc(sdc_f)
    # Add bitstream-related SDC
    if bitstream_sdc_fname:
        tcl_writer.add_sdc(bitstream_sdc_fname)
    else:
        raise Exception("Required SDC from bitstream for benchmark timing analysis is not found!")

    # use a constant
    tcl_writer.set_design_name(task_mgr.report_benchmark_timing_design_name(sta_task, curr_design))

    # Set report file
    for report_idx in task_mgr.report_benchmark_timing_reports(sta_task):
        rpt_name = task_mgr.report_benchmark_timing_report_name(sta_task, report_idx)
        rpt_fpath = task_mgr.report_benchmark_timing_report_path(sta_task, curr_design, report_idx)
        rpt_cmd = task_mgr.report_benchmark_timing_report_command(sta_task, curr_design, report_idx)
        rpt_no_ts = task_mgr.report_benchmark_timing_report_remove_time_stamp(sta_task, report_idx)
        tcl_writer.add_report_benchmark_timing_file(rpt_name, rpt_fpath, rpt_cmd, rpt_no_ts)

    # Output to file
    os.makedirs(os.path.dirname(tcl_fname), exist_ok=True)
    tcl_writer.write(tcl_fname)

    end_time = time.time()
    time_diff = timedelta(seconds=(end_time - start_time))

    time_str = "Write tcl took " + str(time_diff)
    logging.info(time_str)

    return num_errors


#####################################################################
# Generate the tcl script for a QREF task for reporting power purpose
#####################################################################
def generate_qref_report_power_tcl_file(
    tclfname,
    rootdir,
    task_mgr,
    device_mgr,
    use_custom_pdk,
    bitstream_sdc_fname,
    pwr_task,
    curr_design,
    no_spef,
):
    # Log runtime
    start_time = time.time()

    num_errors = 0

    logging.info("Writing tcl file '" + str(tcl_fname) + "'...")

    tcl_writer = qref_tcl_writer.QrefTclWriter()
    tcl_writer.set_purpose_report_power()
    tcl_writer.set_time_unit(task_mgr.time_unit())
    # Fill data
    tcl_writer.add_appvar("power_enable_analysis", "true")
    tcl_writer.add_appvar("power_analysis_mode", task_mgr.report_power_method(pwr_task))
    tcl_writer.add_appvar("power_report_leakage_breakdown", "true")

    num_errors += generate_qref_tcl_common_part(
        tcl_writer,
        task_mgr,
        device_mgr,
        use_custom_pdk,
        rootdir,
        task_mgr.report_power_design_name(pwr_task, curr_design),
        no_spef,
    )

    # Add user-specified sdc
    for sdc_f in task_mgr.report_power_sdc(pwr_task):
        tcl_writer.add_sdc(sdc_f)
    # Add bitstream-related SDC
    if bitstream_sdc_fname:
        tcl_writer.add_sdc(bitstream_sdc_fname)

    # Add activity
    # - If users does not provide a strip path, use the default one
    if task_mgr.report_power_method(pwr_task) == qref_task_manager.POWER_ANALYSIS_TIMEBASED:
        activity_type = task_mgr.report_power_activity_type(pwr_task)
        activity_file = task_mgr.report_power_activity_file(pwr_task, curr_design)
        activity_strip_path = task_mgr.report_power_activity_strip_path(pwr_task, curr_design)
        tcl_writer.add_activity(
            activity_type,
            activity_file,
            activity_strip_path,
        )

    # use a constant
    tcl_writer.set_design_name(task_mgr.report_power_design_name(pwr_task, curr_design))

    # Set report file
    for report_idx in task_mgr.report_power_reports(pwr_task):
        rpt_name = task_mgr.report_power_report_name(pwr_task, report_idx)
        rpt_fpath = task_mgr.report_power_report_path(pwr_task, curr_design, report_idx)
        rpt_cmd = task_mgr.report_power_report_command(pwr_task, curr_design, report_idx)
        rpt_no_ts = task_mgr.report_power_report_remove_time_stamp(pwr_task, report_idx)
        tcl_writer.add_report_power_file(rpt_name, rpt_fpath, rpt_cmd, rpt_no_ts)

    # Output to file
    os.makedirs(os.path.dirname(tcl_fname), exist_ok=True)
    tcl_writer.write(tcl_fname)

    end_time = time.time()
    time_diff = timedelta(seconds=(end_time - start_time))

    time_str = "Write tcl took " + str(time_diff)
    logging.info(time_str)

    return num_errors


#####################################################################
# Generate bitstream-correlated SDC files based on the selected device
# For Alkaid v0.5 devices,
#  - Gate-level: apply bitstream-to-sdc conversion
#  - Post-layout-level: apply bitstream reordering and then bitstream-to-sdc conversion
#####################################################################
def generate_sta_task_bitstream_sdc(task_mgr, sta_task, device_mgr, qref_rundir):
    # Output file is always under the qref runtime directory
    sdc_fname = os.path.join(os.getcwd(), qref_rundir, BITSTREAM_SDC_FNAME)

    sdc_mgr = qref_sdc_manager.QrefSdcManager()
    sdc_mgr.set_input_bitstream_base_file(task_mgr.report_timing_bitstream_base_file(sta_task))
    sdc_mgr.set_input_bitstream_value_file(task_mgr.report_timing_bitstream_value_file(sta_task))
    sdc_mgr.set_device_name(task_mgr.device_name())
    sdc_mgr.set_device_version(task_mgr.device_version())
    sdc_mgr.set_output_sdc_file(sdc_fname)
    status = sdc_mgr.run_bitstream2sdc()
    if status:
        exit(error_codes["ERROR"])

    return sdc_fname


#####################################################################
# Generate bitstream-correlated SDC files based on the selected device
# For Alkaid v0.5 devices,
#  - Gate-level: apply bitstream-to-sdc conversion
#  - Post-layout-level: apply bitstream reordering and then bitstream-to-sdc conversion
#####################################################################
def generate_benchmark_sta_task_bitstream_sdc(
    task_mgr, sta_task, device_mgr, qref_rundir, curr_design
):
    # Output file is always under the qref runtime directory
    sdc_fname = os.path.join(os.getcwd(), qref_rundir, BITSTREAM_SDC_FNAME)

    sdc_mgr = qref_sdc_manager.QrefSdcManager()
    sdc_mgr.set_input_bitstream_base_file(
        task_mgr.report_benchmark_timing_bitstream_base_file(sta_task, curr_design)
    )
    sdc_mgr.set_input_bitstream_value_file(
        task_mgr.report_benchmark_timing_bitstream_value_file(sta_task, curr_design)
    )
    sdc_mgr.set_device_name(task_mgr.device_name())
    sdc_mgr.set_device_version(task_mgr.device_version())
    sdc_mgr.set_output_sdc_file(sdc_fname)
    status = sdc_mgr.run_bitstream2sdc()
    if status:
        exit(error_codes["ERROR"])

    return sdc_fname


#####################################################################
# Generate bitstream-correlated SDC files based on the selected device
# For Alkaid v0.5 devices,
#  - Gate-level: apply bitstream-to-sdc conversion
#  - Post-layout-level: apply bitstream reordering and then bitstream-to-sdc conversion
#####################################################################
def generate_power_task_bitstream_sdc(task_mgr, pwr_task, device_mgr, qref_rundir, curr_design):
    # Output file is always under the qref runtime directory
    sdc_fname = os.path.join(os.getcwd(), qref_rundir, BITSTREAM_SDC_FNAME)

    sdc_mgr = qref_sdc_manager.QrefSdcManager()
    sdc_mgr.set_input_bitstream_base_file(
        task_mgr.report_power_bitstream_base_file(pwr_task, curr_design)
    )
    sdc_mgr.set_input_bitstream_value_file(
        task_mgr.report_power_bitstream_value_file(pwr_task, curr_design)
    )
    sdc_mgr.set_device_name(task_mgr.device_name())
    sdc_mgr.set_device_version(task_mgr.device_version())
    sdc_mgr.set_output_sdc_file(sdc_fname)
    status = sdc_mgr.run_bitstream2sdc()
    if status:
        exit(error_codes["ERROR"])

    return sdc_fname


def setup_job_manager_with_report_timing_tasks(root_dir, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, no_spef):
    for sta_task in task_mgr.report_timing_tasks():
        for sta_design in task_mgr.report_timing_designs(sta_task):
            job_name = (
                "timing_"
                + task_mgr.report_timing_task_name(sta_task)
                + "_"
                + task_mgr.report_timing_current_design(sta_task, sta_design)
            )
            job_mgr.create_job(job_name)
            qref_job_rundir = job_mgr.qref_rundir(job_name)
            # Generate SDC based on bitstream files
            bitstream_sdc_fname = ""
            if task_mgr.report_timing_require_bitstream(sta_task):
                bitstream_sdc_fname = generate_sta_task_bitstream_sdc(
                    task_mgr, sta_task, device_mgr, qref_job_rundir
                )

            curr_tool = task_mgr.report_timing_task_sta_tool(sta_task)
            # Generate tcl script to run QREF
            tcl_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_script(curr_tool))
            log_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_log(curr_tool))
            num_errors += generate_qref_report_timing_tcl_file(
                tcl_fpath,
                root_dir,
                task_mgr,
                device_mgr,
                bitstream_sdc_fname,
                sta_task,
                sta_design,
                no_spef,
            )
            job_mgr.set_tcl_script(job_name, tcl_fpath)

            # Config the tool, binary and args for the current job
            cust_args = {}
            cust_args[qref_tool_manager.RUNTIME_SCRIPT_KEYWORD] = [str(os.path.abspath(tcl_fpath))]
            cust_args[qref_tool_manager.RUNTIME_LOG_KEYWORD] = [str(os.path.abspath(log_fpath))]
            curr_tool_bin = tool_mgr.binary_path(curr_tool)
            curr_tool_args = tool_mgr.tool_args(curr_tool, cust_args)
            job_mgr.set_job_log(job_name, log_fpath)
            job_mgr.set_job_log_in_args(job_name, tool_mgr.log_in_args(curr_tool))
            job_mgr.set_tool(job_name, curr_tool, curr_tool_bin, curr_tool_args)

            if task_mgr.report_timing_contain_timing_path(sta_task):
                rpt_dir.append(task_mgr.report_timing_report_file(sta_task, sta_design))

    return 0

def setup_job_manager_with_report_power_tasks(root_dir, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, no_spef):
    for pwr_task in task_mgr.report_power_tasks():
        for pwr_design in task_mgr.report_power_designs(pwr_task):
            job_name = (
                "power_"
                + task_mgr.report_power_task_name(pwr_task)
                + "_"
                + task_mgr.report_power_design_name(pwr_task, pwr_design)
            )
            job_mgr.create_job(job_name)
            qref_job_rundir = job_mgr.qref_rundir(job_name)

            # Generate SDC based on bitstream files
            bitstream_sdc_fname = ""
            if task_mgr.report_power_require_bitstream(pwr_task):
                bitstream_sdc_fname = generate_power_task_bitstream_sdc(
                    task_mgr, pwr_task, device_mgr, qref_job_rundir, pwr_design
                )
            curr_tool = task_mgr.report_power_task_sta_tool(pwr_task)
            # Generate tcl script to run QREF
            tcl_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_script(curr_tool))
            log_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_log(curr_tool))
            num_errors += generate_qref_report_power_tcl_file(
                tcl_fpath,
                root_dir,
                task_mgr,
                device_mgr,
                bitstream_sdc_fname,
                pwr_task,
                pwr_design,
                no_spef,
            )
            job_mgr.set_tcl_script(job_name, tcl_fpath)
            # Config the tool, binary and args for the current job
            cust_args = {}
            cust_args[qref_tool_manager.RUNTIME_SCRIPT_KEYWORD] = [str(os.path.abspath(tcl_fpath))]
            cust_args[qref_tool_manager.RUNTIME_LOG_KEYWORD] = [str(os.path.abspath(log_fpath))]
            curr_tool_bin = tool_mgr.binary_path(curr_tool)
            curr_tool_args = tool_mgr.tool_args(curr_tool, cust_args)
            job_mgr.set_job_log(job_name, log_fpath)
            job_mgr.set_job_log_in_args(job_name, tool_mgr.log_in_args(curr_tool))
            job_mgr.set_tool(job_name, curr_tool, curr_tool_bin, curr_tool_args)

            for rpt_idx in task_mgr.report_power_reports(pwr_task):
                rpt_dir.append(task_mgr.report_power_report_path(pwr_task, pwr_design, rpt_idx))

    return 0

def setup_job_manager_with_report_benchmark_timing_tasks(root_dir, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, no_spef):
    for sta_task in task_mgr.report_benchmark_timing_tasks():
        for sta_design in task_mgr.report_benchmark_timing_designs(sta_task):
            job_name = (
                "timing_"
                + task_mgr.report_benchmark_timing_task_name(sta_task)
                + "_"
                + task_mgr.report_benchmark_timing_design_name(sta_task, sta_design)
            )
            job_mgr.create_job(job_name)
            qref_job_rundir = job_mgr.qref_rundir(job_name)
            # Generate SDC based on bitstream files
            bitstream_sdc_fname = ""
            if task_mgr.report_benchmark_timing_require_bitstream(sta_task):
                bitstream_sdc_fname = generate_benchmark_sta_task_bitstream_sdc(
                    task_mgr, sta_task, device_mgr, qref_job_rundir, sta_design
                )
            else:
                raise Exception(
                    f"Benchmark timing task '{sta_task}' missing the required bitstream!"
                )

            curr_tool = task_mgr.report_benchmark_timing_task_sta_tool(sta_task)
            # Generate tcl script to run QREF
            tcl_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_script(curr_tool))
            log_fpath = generate_qref_runtime_fpath(qref_job_rundir, tool_mgr.runtime_log(curr_tool))
            num_errors += generate_qref_report_benchmark_timing_tcl_file(
                tcl_fpath,
                root_dir,
                task_mgr,
                device_mgr,
                bitstream_sdc_fname,
                sta_task,
                sta_design,
                no_spef,
            )
            job_mgr.set_tcl_script(job_name, tcl_fname)
            # Config the tool, binary and args for the current job
            cust_args = {}
            cust_args[qref_tool_manager.RUNTIME_SCRIPT_KEYWORD] = [str(os.path.abspath(tcl_fpath))]
            cust_args[qref_tool_manager.RUNTIME_LOG_KEYWORD] = [str(os.path.abspath(log_fpath))]
            curr_tool_bin = tool_mgr.binary_path(curr_tool)
            curr_tool_args = tool_mgr.tool_args(curr_tool, cust_args)
            job_mgr.set_job_log(job_name, log_fpath)
            job_mgr.set_job_log_in_args(job_name, tool_mgr.log_in_args(curr_tool))
            job_mgr.set_tool(job_name, curr_tool, curr_tool_bin, curr_tool_args)

            for rpt_idx in task_mgr.report_benchmark_timing_reports(sta_task):
                rpt_dir.append(
                    task_mgr.report_benchmark_timing_report_path(sta_task, sta_design, rpt_idx)
                )

    return 0

def report_timing_summary_tasks(rpt_mgr, task_mgr):
    logging.info(f"Generating Qref timing report summary...")
    for task_id in task_mgr.timing_summary_tasks():
        rpt_task_id = rpt_mgr.create_timing_report_task(
            task_mgr.timing_summary_task_name(task_id)
        )
        for ttask_id in task_mgr.timing_summary_report_timing_tasks(task_id):
            rpt_timing_task_name = task_mgr.timing_summary_report_timing_task_name(
                task_id, ttask_id
            )
            rpt_timing_task_id = task_mgr.find_report_timing_task_by_name(rpt_timing_task_name)
            for rpt_timing_dsgn_id in task_mgr.report_timing_designs(rpt_timing_task_id):
                rpt_timing_dsgn_name = task_mgr.report_timing_current_design(
                    rpt_timing_task_id, rpt_timing_dsgn_id
                )
                if task_mgr.report_timing_contain_timing_path(task_id):
                    timing_rpt_file = task_mgr.report_timing_report_file(
                        rpt_timing_task_id, rpt_timing_dsgn_id
                    )
                    if timing_rpt_file:
                        rpt_mgr.add_timing_report_file_to_task(
                            rpt_task_id, rpt_timing_dsgn_name, timing_rpt_file
                        )
                        # Add parsing options
                        rpt_mgr.set_timing_report_allow_unconstrained_path(
                            rpt_task_id,
                            task_mgr.timing_summary_allow_unconstrained_path(task_id),
                        )
                    else:
                        raise Exception(
                            f"Invalid task name '{rpt_timing_task_name}' for report timing! Please double check if it does exist in your configuration file!"
                        )
        for bm_ttask_id in task_mgr.timing_summary_report_benchmark_timing_tasks(task_id):
            bm_rpt_timing_task_name = task_mgr.timing_summary_report_benchmark_timing_task_name(
                task_id, bm_ttask_id
            )
            bm_timing_rpt_file = task_mgr.find_report_benchmark_timing_report_file(
                bm_rpt_timing_task_name
            )
            bm_timing_task_id = task_mgr.find_report_benchmark_timing_task_index(
                bm_rpt_timing_task_name
            )
            bm_timing_dsgn_name = task_mgr.report_benchmark_timing_design_name(
                bm_timing_task_id, 0
            )
            for curr_rpt_fpath in bm_timing_rpt_file:
                if curr_rpt_fpath:
                    rpt_mgr.add_timing_report_file_to_task(
                        rpt_task_id, bm_timing_dsgn_name, curr_rpt_fpath
                    )
                    # Add parsing options
                    rpt_mgr.set_timing_report_allow_unconstrained_path(
                        rpt_task_id, task_mgr.timing_summary_allow_unconstrained_path(task_id)
                    )
                else:
                    raise Exception(
                        f"Invalid task name '{bm_rpt_timing_task_name}' for report timing! Please double check if it does exist in your configuration file!"
                    )
        rpt_mgr.parse_timing_reports_by_task(task_id)
        if task_mgr.timing_summary_table(task_id):
            rpt_mgr.write_timing_table(task_id, task_mgr.timing_summary_table(task_id))
        if task_mgr.timing_summary_yaml(task_id):
            scfac = task_mgr.timing_summary_yaml_scale_factor(task_id)
            if args.no_scaling_factor:
                logging.info(
                    "User choose to ignore scaling factor from task configuration file"
                )
                scfac = 1.0
            rpt_mgr.write_timing_variable_to_yaml(
                task_id,
                task_mgr.timing_summary_yaml(task_id),
                task_mgr.timing_summary_append_yaml(task_id),
                task_mgr.timing_summary_yaml_variables(task_id),
                task_mgr.timing_summary_yaml_timing_data(task_id),
                task_mgr.timing_summary_yaml_data_type(task_id),
                scfac,
            )
        if task_mgr.timing_summary_csv(task_id):
            rpt_mgr.write_timing_variable_to_csv(
                task_id,
                task_mgr.timing_summary_csv(task_id),
                task_mgr.timing_summary_append_csv(task_id),
                task_mgr.timing_summary_csv_variables(task_id),
                task_mgr.timing_summary_csv_timing_data(task_id),
            )
        if task_mgr.timing_summary_histogram(task_id):
            rpt_mgr.write_timing_histogram(
                task_id,
                task_mgr.timing_summary_histogram(task_id),
                task_mgr.timing_summary_task_name(task_id),
            )
        if task_mgr.timing_summary_bar(task_id):
            rpt_mgr.write_timing_bar(
                task_id,
                task_mgr.timing_summary_bar(task_id),
                task_mgr.timing_summary_task_name(task_id),
            )

    logging.info(f"Done")
    return 0

def report_power_summary_tasks(rpt_mgr, task_mgr):
    logging.info(f"Generating Qref power report summary...")
    # write power summary report
    for task_id in task_mgr.power_summary_tasks():
        rpt_task_id = rpt_mgr.create_power_report_task(
            task_mgr.power_summary_task_name(task_id)
        )
        for ttask_id in task_mgr.power_summary_report_power_tasks(task_id):
            rpt_power_task_name = task_mgr.power_summary_report_power_task_name(
                task_id, ttask_id
            )
            power_rpt_file = task_mgr.find_report_power_report_file(
                rpt_power_task_name, task_id
            )
            if not power_rpt_file:
                raise Exception(
                    f"Invalid task name '{rpt_power_task_name}' for report power! Please double check if it does exist in your configuration file!"
                )

            for pwr_rpt_file in power_rpt_file:
                if pwr_rpt_file:
                    ppp = rpt_mgr.add_power_report_file_to_task(rpt_task_id, pwr_rpt_file)
                else:
                    raise Exception(
                        f"Invalid task name '{rpt_power_task_name}' for report power! Please double check if it does exist in your configuration file!"
                    )
            histogram_type = task_mgr.get_power_histogram_type(ttask_id)
            histogram_type_hierachy_level = task_mgr.get_power_histogram_type_hierachy_level(
                ttask_id
            )
            distribution_type_hierachy_level = (
                task_mgr.get_power_distribution_type_hierachy_level(ttask_id)
            )
            distribution_type = task_mgr.get_power_distribution_type(ttask_id)
            csv_type_hierachy_level = task_mgr.get_power_csv_type_hierachy_level(ttask_id)
            csv_type = task_mgr.get_power_csv_type(ttask_id)

        rpt_mgr.parse_power_reports_by_task(task_id)
        if task_mgr.power_summary_histogram(task_id):
            rpt_mgr.write_power_histogram(
                task_id,
                task_mgr.power_summary_histogram(task_id),
                task_mgr.power_summary_task_name(task_id),
                histogram_type,
                histogram_type_hierachy_level,
            )

        if task_mgr.power_summary_csv(task_id):
            rpt_mgr.write_power_variable_to_csv(
                task_id, task_mgr.power_summary_csv(task_id), csv_type, csv_type_hierachy_level
            )
        if task_mgr.power_summary_distribution(task_id):
            rpt_mgr.write_power_distribution(
                task_id,
                task_mgr.power_summary_distribution(task_id),
                distribution_type,
                distribution_type_hierachy_level,
            )

    logging.info(f"Done")
    return 0

#####################################################################
# Main function
#####################################################################
if __name__ == "__main__":
    # Execute when the module is not initialized from an import statement

    # Parse the options and apply sanity checks
    parser = argparse.ArgumentParser(description="Run a STA task for timing/power analysis")
    parser.add_argument("--config", required=True, help="The task configuration file")
    parser.add_argument(
        "--power_report_summary",
        default="power_report_summary.rpt",
        help="The summary report extracted from the original power report generated by QREF",
    )
    parser.add_argument(
        "--root_directory",
        default=".",
        help="The root directory to search pdk, netlists etc. which are required by the task",
    )
    parser.add_argument(
        "--tool_config",
        required=True,
        help="The tool configuration for available STA tools and their arguments",
    )
    parser.add_argument(
        "--pdk_config",
        required=True,
        help="The PDK configuration for a PDK. Once defined, the pdk setting in your task configuration will be overwritten except the corner selection.",
    )

    parser.add_argument(
        "--file_generation_only",
        action="store_true",
        help="Only generate input files for QREF flow, skip running PTPX",
    )
    parser.add_argument(
        "-ont",
        "--overwrite_netlist_type",
        default=OPTION_NETLIST_TYPE_FROM_CONFIG,
        type=str,
        help="Overwrite the netlist type through command-line option. This has a higher priority than the task configuration file. By default (if not defined), it follows the task configuration file. Available values are [rtl|gl|pl]",
    )
    parser.add_argument(
        "--no_spef",
        action="store_true",
        help="Force to ignore RC parasitics from SPEF file when running QREF. Useful to diagnose post-layout netlists",
    )
    parser.add_argument(
        "--no_scaling_factor",
        action="store_true",
        help="Force to ignore scaling factor which may apply on timing report (yaml). Useful for post-layout netlists",
    )
    parser.add_argument(
        "--parse_report_only",
        action="store_true",
        help="Only parse the reports and generate a report summary, skip file generation and running QREF",
    )
    parser.add_argument(
        "--qref_rundir", default="_qref", help="The runtime directory to execute QREF task"
    )
    parser.add_argument(
        "--log_file",
        type=str,
        default=None,
        help="Specify a log file to which all the messages will be outputted to. If not specified, no log file will be created",
    )
    parser.add_argument(
        "--log_mode",
        choices=["file", "both"],
        default="both",
        help="Output to file only or both terminal and file. Can be [ file | both ]. In file mode, all the outputs will be save in the log file and nothing shown in terminal.",
    )

    parser.add_argument(
        "-j",
        "--jobs",
        type=int,
        default="2",
        help="The maximum number of jobs to be run in parallel",
    )

    # Log runtime
    start_time = time.time()
    # Parse command-line option and setup logging
    args = parser.parse_args()
    setup_logging(args.log_file, args.log_mode)

    num_errors = 0

    # Read task configuration
    task_mgr = qref_task_manager.QrefTaskManager()
    task_mgr.load(args.config)
    # Read tool configuration
    tool_mgr = qref_tool_manager.QrefToolManager()
    tool_mgr.load(args.tool_config)

    # Read device data by 
    device_mgr = qref_device_manager.QrefDeviceManager()
    logging.info(f"Loading the PDK settings from\n\t{args.pdk_config}")
    device_mgr.load(args.pdk_config)

    # Perform overload netlist type from the command-line option, which has a higher priority than the netlist type in task configuration file
    if args.overwrite_netlist_type != OPTION_NETLIST_TYPE_FROM_CONFIG:
        if not task_mgr.valid_netlist_type(args.overwrite_netlist_type, True):
            exit(error_codes["ERROR"])
        logging.info(f"User choose to overwrite the netlist type from command-line option: {args.overwrite_netlist_type}")
        task_mgr.set_netlist_type(args.overwrite_netlist_type, True)

    # Sanity checks
    for sta_task in task_mgr.report_timing_tasks():
        if len(
            task_mgr.report_timing_designs(sta_task)
        ) > 1 and not task_mgr.report_timing_require_separate_report_file(sta_task):
            logging.error(
                f"When more than 1 design is defined in task '{self.report_timing_task_name(sta_task)}', the keyword [current_design] should be used to separate the report date to individual files"
            )
            exit(error_codes["ERROR"])

    # Initialize job manager to load all the STA tasks from task configuration file
    job_mgr = qref_job_manager.QrefJobManager()
    job_mgr.set_runtime_dir_prefix(args.qref_rundir)
    rpt_dir = []
    # For each task: timing analysis, power analysis or benchmark timing analysis task
    num_errors += setup_job_manager_with_report_timing_tasks(args.root_directory, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, args.no_spef)
    num_errors += setup_job_manager_with_report_power_tasks(args.root_directory, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, args.no_spef)
    num_errors += setup_job_manager_with_report_benchmark_timing_tasks(args.root_directory, task_mgr, device_mgr, tool_mgr, job_mgr, rpt_dir, args.no_spef)

    # Run QREF and check errors
    if args.file_generation_only or args.parse_report_only:
        logging.info("User selects to skip running Qref jobs.")
    else:
        # Create report directories so that primetime do not stop on the error
        for rdir in rpt_dir:
            os.makedirs(os.path.dirname(rdir), exist_ok=True)
        job_mgr.run_qref_all(args.jobs, True)
        num_errors += job_mgr.num_errors()
        if num_errors:
            logging.info(f"Qref job finished with {num_errors} errors")
        else:
            logging.info(f"Qref job finished successfully")

    if args.parse_report_only:
        rpt_mgr = qref_report_manager.QrefReportManager()
        rpt_mgr.set_time_unit(task_mgr.time_unit2float())
        # Read QREF reports and generate final report
        num_errors += report_timing_summary_tasks(rpt_mgr, task_mgr)
        num_errors += report_power_summary_tasks(rpt_mgr, task_mgr)

    end_time = time.time()
    time_diff = timedelta(seconds=(end_time - start_time))

    time_str = "Running Qref analysis took " + str(time_diff)
    logging.info(time_str)

    if num_errors == 0:
        exit(error_codes["SUCCESS"])
    else:
        exit(error_codes["ERROR"])
