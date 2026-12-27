import logging
import os
import re
import shlex
import subprocess
import threading
import time
from datetime import datetime, timedelta

# Constants
QREF_LOG_FILE = "qref_run.log"
SPACE_LIMIT = 80  # Maximum space tuned for the screen width


# Class of a QREF job run manager
class QrefJobManager:
    def __init__(self):
        # Internal data
        self.__new_thread_wait_time_ = 1  # [sec.] Stagger job launches
        self.__rundir_prefix_ = "_qref"
        self.__job_names_ = []
        self.__job_tool_names_ = []
        self.__job_tool_bins_ = []
        self.__job_tool_args_ = []
        self.__job_logs_ = []  # Log file of each job (relative to its run directory, or absolute)
        # Flag if the tool arguments already specify the log file (no shell redirect needed)
        self.__job_log_in_args_ = []
        self.__tcl_scripts_ = []
        # Directory when QREF is actually called. All the intermediate files will be kept there
        self.__rundirs_ = []
        self.__error_counts_ = []  # Flag if QREF run is successful or not
        # Constants
        self.__SNPS_PT_TOOL_NAME_ = "snps_pt"
        self.__OPENSTA_TOOL_NAME_ = "opensta"
        self.__SUPPORTED_TOOLS_ = [self.__SNPS_PT_TOOL_NAME_, self.__OPENSTA_TOOL_NAME_]

    # Find the index of a job, which must have been created
    def __job_index(self, job_name):
        if job_name not in self.__job_names_:
            raise Exception("Intend to access/mutate a job which has not been created!")
        return self.__job_names_.index(job_name)

    # Set default runtime directory name
    def set_runtime_dir_prefix(self, val):
        self.__rundir_prefix_ = val

    # Create a new job
    def create_job(self, job_name):
        if job_name in self.__job_names_:
            raise Exception(
                "Duplicated job names: another job has already been created under the same name!"
            )
        self.__job_names_.append(job_name)
        self.__job_tool_names_.append("")
        self.__job_tool_bins_.append("")
        self.__job_tool_args_.append("")
        self.__job_logs_.append(QREF_LOG_FILE)
        self.__job_log_in_args_.append(False)
        self.__tcl_scripts_.append("")
        self.__rundirs_.append(self.__rundir_prefix_ + "_" + job_name)
        self.__error_counts_.append(0)

    # Get the runtime directory for a given job
    def qref_rundir(self, job_name):
        return self.__rundirs_[self.__job_index(job_name)]

    # Set the runtime directory to execute QREF job
    def set_runtime_dir(self, job_name, val):
        self.__rundirs_[self.__job_index(job_name)] = val

    # Get the log file of a given job. A relative path is relative to the job's runtime directory
    def qref_log(self, job_name):
        return self.__job_logs_[self.__job_index(job_name)]

    # Get the log file of a given job as an absolute path
    def qref_log_abspath(self, job_name):
        job_idx = self.__job_index(job_name)
        # os.path.join keeps the log path as is when it is already absolute
        return os.path.abspath(os.path.join(self.__rundirs_[job_idx], self.__job_logs_[job_idx]))

    # Set the log file of a given job. Default is QREF_LOG_FILE
    def set_job_log(self, job_name, val):
        self.__job_logs_[self.__job_index(job_name)] = val

    # Set True when tool_args already direct the tool to write the job log
    def set_job_log_in_args(self, job_name, val):
        self.__job_log_in_args_[self.__job_index(job_name)] = val

    # Set the tool to run a job
    # log_in_args: set True when tool_args already direct the tool to write the job log.
    # Otherwise the job log is captured by redirecting stdout
    def set_tool(self, job_name, tool_name, tool_bin, tool_args, log_in_args=False):
        job_idx = self.__job_index(job_name)
        if tool_name not in self.__SUPPORTED_TOOLS_:
            raise Exception(
                f"Invalid tool name '{tool_name}'. Expect one of the following: {self.__SUPPORTED_TOOLS_}"
            )
        self.__job_tool_names_[job_idx] = tool_name
        self.__job_tool_bins_[job_idx] = tool_bin
        self.__job_tool_args_[job_idx] = tool_args
        self.__job_log_in_args_[job_idx] = log_in_args

    # Change the tool binary of a job
    def set_job_bin(self, job_name, val):
        self.__job_tool_bins_[self.__job_index(job_name)] = val

    # Change the tool arguments of a job
    def set_job_args(self, job_name, val):
        self.__job_tool_args_[self.__job_index(job_name)] = val

    def job_tool_name(self, job_name):
        return self.__job_tool_names_[self.__job_index(job_name)]

    def job_bin(self, job_name):
        return self.__job_tool_bins_[self.__job_index(job_name)]

    def job_args(self, job_name):
        return self.__job_tool_args_[self.__job_index(job_name)]

    # Set the tcl script to run the QREF job
    def set_tcl_script(self, job_name, val):
        self.__tcl_scripts_[self.__job_index(job_name)] = val

    def tcl_script(self, job_name):
        return self.__tcl_scripts_[self.__job_index(job_name)]

    # Run a QREF job with a given job name
    def __thread_run_qref(self, thread_sema, job_name, check_log, job_status, job_time, curr_dir):
        job_idx = self.__job_index(job_name)

        with thread_sema:
            start_time = time.time()
            start_time_str = datetime.fromtimestamp(start_time).isoformat()
            time_logging_space = (
                "." * (SPACE_LIMIT - len(job_name) - len(" start at") - len(start_time_str) - 2)
                + " "
            )
            logging.info(job_name + " start at" + time_logging_space + start_time_str)

            # A job counts as failed until it has run to completion
            job_status[job_name] = 1
            try:
                job_status[job_name] = self.__run_job(job_idx, job_name, check_log, curr_dir)
            except Exception:
                logging.exception(f"QREF job '{job_name}' could not be completed")
            finally:
                end_time = time.time()
                job_time[job_name] = timedelta(seconds=(end_time - start_time))
                end_time_str = datetime.fromtimestamp(end_time).isoformat()
                logging.info(job_name + " ends  at" + time_logging_space + end_time_str)

    # Launch the tool of a job and return the number of errors
    def __run_job(self, job_idx, job_name, check_log, curr_dir):
        tool_bin = self.__job_tool_bins_[job_idx]
        if not tool_bin:
            raise Exception(f"No tool binary for job '{job_name}'. Call set_tool() first")
        tcl_script = self.__tcl_scripts_[job_idx]
        if not os.path.isfile(os.path.join(curr_dir, tcl_script)):
            raise Exception(f"Tcl script '{tcl_script}' is not a valid file")

        rundir = os.path.join(curr_dir, self.__rundirs_[job_idx])
        run_cmd = tool_bin + " " + self.__job_tool_args_[job_idx]
        # Capture the log by redirection unless the tool is already told where to write it
        if not self.__job_log_in_args_[job_idx]:
            run_cmd += " > " + shlex.quote(self.__job_logs_[job_idx])
        logging.info(f"Run command:\n\t{run_cmd}\n")
        logging.info(f"Job log: {self.qref_log_abspath(job_name)}")

        # Do not use os.chdir(): the working directory is shared by all the threads
        # Exit code is not enforced: PrimeTime has issues when loading library compilers
        result = subprocess.run(run_cmd, shell=True, check=False, cwd=rundir)

        num_errors = 0
        # 126/127: the shell could not execute the binary at all
        if result.returncode in (126, 127):
            logging.error(f"Cannot execute the tool of job '{job_name}'")
            num_errors += 1
        elif result.returncode != 0:
            logging.warning(f"Job '{job_name}' exited with code {result.returncode}")
        if check_log:
            if self.__job_tool_names_[job_idx] == self.__SNPS_PT_TOOL_NAME_:
                num_errors += self.parse_qref_ptpx_log(job_name)
            if self.__job_tool_names_[job_idx] == self.__OPENSTA_TOOL_NAME_:
                num_errors += self.parse_qref_opensta_log(job_name)
        return num_errors

    # Check a QREF log, count the number errors found
    def parse_qref_ptpx_log(self, job_name):
        num_errors = 0
        start_time = time.time()
        log_abspath = self.qref_log_abspath(job_name)
        if not os.path.isfile(log_abspath):
            raise Exception(f"Expect Qref run PTPX log file at '{log_abspath}' but not found!")
        logging.info(f"Checking Qref PTPX log file '{log_abspath}'...")

        with open(log_abspath, "r", errors="replace") as logf:
            for line_num, curr_line in enumerate(logf, start=1):
                is_err = False
                if re.search("Fatal:", curr_line):
                    is_err = True
                if re.search("Error", curr_line):
                    # Add an exception which does not impact the qref run failures; just some env setup issue
                    if (
                        curr_line
                        != "Error: Library Compiler executable path is not set. (PT-063)\n"
                    ):
                        is_err = True
                if is_err:
                    logging.error(f"Qref PTPX run error [LINE {line_num}]: {curr_line.rstrip()}")
                    num_errors += 1

        time_diff = timedelta(seconds=(time.time() - start_time))
        logging.info("Checking Qref PTPX log file took " + str(time_diff))
        return num_errors

    # Check a QREF log, count the number errors found
    def parse_qref_opensta_log(self, job_name):
        num_errors = 0
        start_time = time.time()
        log_abspath = self.qref_log_abspath(job_name)
        if not os.path.isfile(log_abspath):
            raise Exception(f"Expect Qref OpenSTA run log file at '{log_abspath}' but not found!")
        logging.info(f"Checking Qref OpenSTA log file '{log_abspath}'...")

        with open(log_abspath, "r", errors="replace") as logf:
            for line_num, curr_line in enumerate(logf, start=1):
                is_err = False
                if re.search("Fatal:", curr_line):
                    is_err = True
                if re.search("Error", curr_line):
                    is_err = True
                if is_err:
                    logging.error(f"Qref OpenSTA run error [LINE {line_num}]: {curr_line.rstrip()}")
                    num_errors += 1

        time_diff = timedelta(seconds=(time.time() - start_time))
        logging.info("Checking Qref OpenSTA log file took " + str(time_diff))
        return num_errors


    # Run all QREF jobs with a given maximum number of jobs in parallel
    def run_qref_all(self, max_num_jobs, check_log):
        thread_sema = threading.BoundedSemaphore(value=max_num_jobs)
        thread_list = []

        # Job status dashboard
        job_status = {}
        job_time = {}

        curr_dir = os.getcwd()

        for key in self.__job_names_:
            curr_thread = threading.Thread(
                target=self.__thread_run_qref,
                args=(thread_sema, key, check_log, job_status, job_time, curr_dir),
            )
            curr_thread.start()
            thread_list.append(curr_thread)
            time.sleep(self.__new_thread_wait_time_)

        for curr_thread in thread_list:
            curr_thread.join()

        num_passed_jobs = 0
        for job_idx, key in enumerate(self.__job_names_):
            curr_job_status = job_status[key]
            logging_space = " " + "." * (SPACE_LIMIT - len(key) - 2) + " "
            self.__error_counts_[job_idx] += curr_job_status
            if curr_job_status == 0:
                logging.info(key + logging_space + "[Pass]")
                num_passed_jobs += 1
            else:
                logging.info(key + logging_space + "[Fail]")
            # Show runtime
            time_str = "took " + str(job_time[key])
            time_logging_space = "." * (SPACE_LIMIT - len(key) - len(time_str) - 2) + " "
            logging.info(key + time_logging_space + time_str)

        # Show a final summary on pass rate
        total_num_jobs = len(self.__job_names_)
        logging.info("Finished " + str(total_num_jobs) + " Qref jobs")
        logging.info("\tPassed " + str(num_passed_jobs))
        logging.info("\tFailed " + str(total_num_jobs - num_passed_jobs))

    # Check if run is successful
    def num_errors(self):
        return sum(self.__error_counts_)

    # Clear all the data
    def clear(self):
        self.__init__()
