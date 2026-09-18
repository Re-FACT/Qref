import logging
import yaml
import os
import re

# Constants
DEVICE_TAG = "device"
DEVICE_NAME_TAG = "name"
DEVICE_VERSION_TAG = "version"
TECH_TAG = "technology"
TECH_ROOT_TAG = "root"
TECH_CORNER_TAG = "corner"
TECH_CORNER_PVT_TAG = "pvt"
NETLIST_TAG = "netlist"
NETLIST_TYPE_TAG = "type"
NETLIST_ROOT_TAG = "root"
NETLIST_EXCLUDE_TAG = "exclude"
NETLIST_ONCHIPVARIATION_TAG = "on_chip_variation"
NETLIST_LINKPATH_TAG = "link_path"
RCPARASITICS_TAG = "rc_parasitics"
RCPARASITICS_INCLUDE_TAG = "include"
RCPARASITICS_ROOT_TAG = "root"
# Units
UNITS_TAG = "units"
UNIT_TIME_TAG = "time"
## Report Area syntax
REPORTAREA_TAG = "report_area"
REPORTAREA_NAME_TAG = "name"
REPORTAREA_CURRENTDESIGN_TAG = "current_design"
REPORTAREA_REPORTFILE_TAG = "report_file"
REPORTAREA_REMOVETIMESTAMP_TAG = "remove_time_stamp"
## Report Power syntax
REPORTPOWER_TAG = "report_power"
REPORTPOWER_NAME_TAG = "name"
REPORTPOWER_DESIGN_TAG = "design"
REPORTPOWER_METHOD_TAG = "method"
REPORTPOWER_VARIABLE_TAG = "variables"
REPORTPOWER_APPVAR_TAG = "appvars"
REPORTPOWER_BENCHMARK_TAG = "benchmark"
REPORTPOWER_BITSTREAM_TAG = "bitstream"
REPORTPOWER_BITSTREAM_BASE_TAG = "base"
REPORTPOWER_BITSTREAM_VALUE_TAG = "value"
REPORTPOWER_SDC_TAG = "sdc"
REPORTPOWER_ACTIVITY_TAG = "activity"
REPORTPOWER_ACTIVITY_STRIPPATH_TAG = "strip_path"
REPORTPOWER_ACTIVITY_TYPE_TAG = "type"
REPORTPOWER_ACTIVITY_FILE_TAG = "file"
REPORTPOWER_REPORT_TAG = "reports"
REPORTPOWER_REPORT_NAME_TAG = "name"
REPORTPOWER_REPORT_PATH_TAG = "path"
REPORTPOWER_REPORT_COMMAND_TAG = "command"
REPORTPOWER_REPORT_REMOVETIMESTAMP_TAG = "remove_time_stamp"
## Report benchmark timing syntax
REPORTBMTIMING_TAG = "report_benchmark_timing"
REPORTBMTIMING_NAME_TAG = "name"
REPORTBMTIMING_DESIGN_TAG = "design"
REPORTBMTIMING_BENCHMARK_TAG = "benchmark"
REPORTBMTIMING_BITSTREAM_TAG = "bitstream"
REPORTBMTIMING_BITSTREAM_BASE_TAG = "base"
REPORTBMTIMING_BITSTREAM_VALUE_TAG = "value"
REPORTBMTIMING_SDC_TAG = "sdc"
REPORTBMTIMING_REPORT_TAG = "reports"
REPORTBMTIMING_REPORT_NAME_TAG = "name"
REPORTBMTIMING_REPORT_PATH_TAG = "path"
REPORTBMTIMING_REPORT_COMMAND_TAG = "command"
REPORTBMTIMING_REPORT_REMOVETIMESTAMP_TAG = "remove_time_stamp"
## Report Timing syntax
REPORTTIMING_TAG = "report_timing"
REPORTTIMING_NAME_TAG = "name"
REPORTTIMING_CURRENTDESIGN_TAG = "current_design"
REPORTTIMING_REPORTFILE_TAG = "report_file"
REPORTTIMING_REMOVETIMESTAMP_TAG = "remove_time_stamp"
REPORTTIMING_PATH_TAG = "path"
REPORTTIMING_PATH_FROMPIN_TAG = "from_pin"
REPORTTIMING_PATH_FROMEDGE_TAG = "from_edge"
REPORTTIMING_PATH_TOPIN_TAG = "to_pin"
REPORTTIMING_PATH_TOEDGE_TAG = "to_edge"
REPORTTIMING_PATH_THROUGHPIN_TAG = "through_pin"
REPORTTIMING_PATH_MAXDELAY_TAG = "max_delay"
REPORTTIMING_PATH_MINDELAY_TAG = "min_delay"
REPORTTIMING_PATH_DELAYTYPE_TAG = "delay_type"
REPORTTIMING_PATH_CLOCKGROUP_TAG = "clock_group"
REPORTTIMING_PATH_NWORST_TAG = "nworst"
REPORTTIMING_PATH_MAXPATHS_TAG = "max_paths"
REPORTTIMING_PATH_SHOWDETAILS_TAG = "show_details"
REPORTTIMING_SAVESESSION_TAG = "save_session"
REPORTTIMING_SDC_TAG = "sdc"
REPORTTIMING_BITSTREAM_TAG = "bitstream"
REPORTTIMING_BITSTREAM_BASE_TAG = "base"
REPORTTIMING_BITSTREAM_VALUE_TAG = "value"
REPORTTIMING_CUSTOM_COMMANDS_TAG = "custom_commands"
REPORTTIMING_CUSTOM_COMMANDS_COMMAND_TAG = "command"
REPORTTIMING_CUSTOM_COMMANDS_REPORT_TAG = "report"
## Timing summary syntax
TIMINGSUMMARY_TAG = "timing_summary"
TIMINGSUMMARY_NAME_TAG = "name"
TIMINGSUMMARY_DISTR_TAG = "distribution"
TIMINGSUMMARY_DISTR_TABLE_TAG = "table"
TIMINGSUMMARY_DISTR_HISTO_TAG = "histogram"
TIMINGSUMMARY_DISTR_BAR_TAG = "barchart"
TIMINGSUMMARY_YAML_TAG = "yaml"
TIMINGSUMMARY_YAML_NAME_TAG = "name"
TIMINGSUMMARY_YAML_VAR_TAG = "variable"
TIMINGSUMMARY_YAML_APPEND_TAG = "append"
TIMINGSUMMARY_YAML_TIMINGDATA_TAG = "timing_data"
TIMINGSUMMARY_YAML_DATATYPE_TAG = "data_type"
TIMINGSUMMARY_YAML_SCALEFACTOR_TAG = "scale_factor"
TIMINGSUMMARY_TIMINGTASKS_TAG = "timing_tasks"
TIMINGSUMMARY_BMTIMINGTASKS_TAG = "benchmark_timing_tasks"
TIMINGSUMMARY_REPORTPARSER_TAG = "report_parser"
TIMINGSUMMARY_REPORTPARSER_ALLOWUNCONSTDPATH_TAG = "allow_unconstrained_path"
TIMINGSUMMARY_CSV_TAG = "csv"
TIMINGSUMMARY_CSV_NAME_TAG = "name"
TIMINGSUMMARY_CSV_VAR_TAG = "variable"
TIMINGSUMMARY_CSV_APPEND_TAG = "append"
TIMINGSUMMARY_CSV_TIMINGDATA_TAG = "timing_data"
## Power summary syntax
POWERSUMMARY_POWERTASKS_TAG = "power_tasks"
POWERSUMMARY_TAG = "power_summary"
POWERSUMMARY_NAME_TAG = "name"
REPORPOWER_TAG = "report_power"
REPORTPOWER_REPORTFILE_TAG = "report_file"
REPORTPOWER_CURRENTDESIGN_TAG = "current_design"
POWERREPORT_TAG = "reports"
POWERREPOER_NAME_TAG = "name"
POWERREPOER_NAME_PATH_TAG = "path"
POWERSUMMARY_HISTOGRAM_TAG = "histogram"
POWERSUMMARY_HISTOGRAM_NAME_TAG = "file"
POWERSUMMARY_DISTRIBUTION_TAG = "distribution"
POWERSUMMARY_DATA_TYPE = "data_type"
POWERSUMMARY_CSV_TAG = "csv"
POWERSUMMARY_CSV_NAME_TAG = "name"
POWERSUMMARY_HISTOGRAM_HIERACHY_LEVEL_TAG = "hierarchy_level"
POWERSUMMARY_DISTRIBUTION_HIERACHY_LEVEL_TAG = "hierarchy_level"
POWERSUMMARY_CSV_HIERACHY_LEVEL_TAG = "hierarchy_level"
POWERSUMMARY_HISTOGRAM_HIERACHY_LEVEL_NAME_TAG = "histogram_hierarchy_level"
POWERSUMMARY_CSV_HIERACHY_LEVEL_NAME_TAG = "csv_hierarchy_level"
POWERSUMMARY_DISTRIBUTION_HIERACHY_LEVEL_NAME_TAG = "distribution_hierarchy_level"
POWERSUMMARY_CSV_DATA_TYPE = "data_type"

NETLIST_TYPE_KEYWORD = "[netlist_type]"
CURRENT_DESIGN_KEYWORD = "[current_design]"
CURRENT_BENCHMARK_KEYWORD = "[current_benchmark]"
CURRENT_TASK_NAME_KEYWORD = "[current_task_name]"


DEVICE_DATA_MAP = {
    "alkaid": {
        "t22ulp": "utils/device_data/alkaid_t22ulp_constants.yml",
        "s40ulp": "utils/device_data/alkaid_s40ulp_constants.yml",
        "s40ll": "utils/device_data/alkaid_s40ll_constants.yml",
        "t22ull": "utils/device_data/alkaid_t22ull_constants.yml",
    }
}

# Constants
POWER_ANALYSIS_TIMEBASED = "time_based"
POWER_ANALYSIS_AVG = "average"
DESIGN_EXT_FILE_TAG = "file:"
DEFAULT_PATH_EDGE = "both"


# Class of a PTPX task manager
class PtpxTaskManager:
    def __init__(self):
        # Internal data
        self.__db_ = {}
        self.__is_dirty_ = True  # By default it should be dirty. After loading data and pass sanity checks, it becomes clean
        # Constants
        self.__NETLIST_TYPE_RTL_ = "rtl"
        self.__NETLIST_TYPE_GL_ = "gl"
        self.__NETLIST_TYPE_PL_ = "pl"
        self.__NETLIST_TYPES_STR_ = [
            self.__NETLIST_TYPE_RTL_,
            self.__NETLIST_TYPE_GL_,
            self.__NETLIST_TYPE_PL_,
        ]
        self.__TIME_UNIT_TYPES_STR_ = [
            "s",
            "ms",
            "us",
            "ns",
            "ps",
        ]

    def __is_key_exist(self, key, path):
        if key in path:
            return True
        return False

    def __report_timing_replace_reserved_words(self, fname, task_idx, design_idx):
        temp_fname = fname
        temp_fname = temp_fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
        temp_fname = temp_fname.replace(
            CURRENT_TASK_NAME_KEYWORD, self.report_timing_task_name(task_idx)
        )
        if design_idx != None:
            temp_fname = temp_fname.replace(
                CURRENT_DESIGN_KEYWORD, self.report_timing_current_design(task_idx, design_idx)
            )
        return temp_fname

    def __report_benchmark_timing_replace_reserved_words(self, fname, task_idx, design_idx):
        temp_fname = fname
        temp_fname = temp_fname.replace(
            CURRENT_BENCHMARK_KEYWORD, self.report_benchmark_timing_benchmark(task_idx)
        )
        temp_fname = temp_fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
        temp_fname = temp_fname.replace(
            CURRENT_TASK_NAME_KEYWORD, self.report_benchmark_timing_task_name(task_idx)
        )
        if design_idx != None:
            temp_fname = temp_fname.replace(
                CURRENT_DESIGN_KEYWORD,
                self.report_benchmark_timing_design_name(task_idx, design_idx),
            )
        return temp_fname

    def __report_power_replace_reserved_words(self, fname, task_idx, design_idx):
        temp_fname = fname
        temp_fname = temp_fname.replace(
            CURRENT_BENCHMARK_KEYWORD, self.report_power_benchmark(task_idx)
        )
        temp_fname = temp_fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
        temp_fname = temp_fname.replace(
            CURRENT_TASK_NAME_KEYWORD, self.report_power_task_name(task_idx)
        )
        if design_idx != None:
            temp_fname = temp_fname.replace(
                CURRENT_DESIGN_KEYWORD, self.report_power_design_name(task_idx, design_idx)
            )
        return temp_fname

    # get the selected device name
    def time_unit(self):
        self.__check_valid()
        if UNITS_TAG in self.__db_ and UNIT_TIME_TAG in self.__db_[UNITS_TAG]:
            return self.__db_[UNITS_TAG][UNIT_TIME_TAG]
        return self.__TIME_UNIT_TYPES_STR_[3]

    # get the selected device name
    def time_unit2float(self):
        curr_time_unit = self.time_unit()
        u_idx = self.__TIME_UNIT_TYPES_STR_.index(curr_time_unit)
        return 10 ** ((0 - u_idx) * 3)

    def valid_time_unit(self, u_type, check):
        if u_type in self.__TIME_UNIT_TYPES_STR_:
            return True
        if check:
            logging.error(
                f"Invalid time unit type '{u_type}'. Expect {self.__TIME_UNIT_TYPES_STR_}"
            )
        return False

    # get the selected device name
    def device_name(self):
        self.__check_valid()
        return self.__db_[DEVICE_TAG][DEVICE_NAME_TAG]

    # get the selected device version
    def device_version(self):
        self.__check_valid()
        return self.__db_[DEVICE_TAG][DEVICE_VERSION_TAG]

    def valid_netlist_type(self, n_type, check):
        if n_type in self.__NETLIST_TYPES_STR_:
            return True
        if check:
            logging.error(f"Invalid netlist type '{n_type}'. Expect {self.__NETLIST_TYPES_STR_}")
        return False

    # get the selected type of netlist
    def netlist_type(self):
        self.__check_valid()
        return self.__db_[NETLIST_TAG][NETLIST_TYPE_TAG]

    def set_netlist_type(self, n_type, check):
        self.__check_valid()
        logging.info(f"Overwrite netlst type from '{self.netlist_type()}' to '{n_type}'")
        if check:
            self.valid_netlist_type(n_type, check)
        self.__db_[NETLIST_TAG][NETLIST_TYPE_TAG] = n_type

    # get if the RC parasitics should be included. Only post-layout netlist can include RC parasitics
    def include_rc_parasitics(self):
        self.__check_valid()
        return (self.netlist_type() == self.__NETLIST_TYPE_PL_) and self.__db_[RCPARASITICS_TAG][
            RCPARASITICS_INCLUDE_TAG
        ]

    # get if the RC parasitics should be included. Only post-layout netlist can include RC parasitics
    def include_on_chip_variation(self):
        self.__check_valid()
        return self.__db_[NETLIST_TAG][NETLIST_ONCHIPVARIATION_TAG]

    # Infer the file name which contains the device data with given device name and version
    def device_data_filename(self, root_dir):
        self.__check_valid()
        root_abspath = os.path.abspath(root_dir)
        dev_name = self.device_name()
        dev_ver = str(self.device_version())
        return os.path.join(root_abspath, DEVICE_DATA_MAP[dev_name][dev_ver])

    # get the Process-Voltage-Temperature corner label
    def corner(self):
        self.__check_valid()
        if TECH_CORNER_TAG not in self.__db_[TECH_TAG]:
            raise Exception(
                f"Required syntax '{TECH_CORNER_TAG}' is not defined under node '{TECH_TAG}' of task configuration file"
            )
        return self.__db_[TECH_TAG][TECH_CORNER_TAG]

    # get the root path of db files
    def db_root(self):
        self.__check_valid()
        return self.__db_[TECH_TAG][TECH_ROOT_TAG]

    # get the root of netlist files
    def netlist_root(self):
        self.__check_valid()
        fname = self.__db_[NETLIST_TAG][NETLIST_ROOT_TAG]
        fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
        return fname

    # get the exclude file lists
    def netlist_exclude_files(self):
        self.__check_valid()
        if NETLIST_EXCLUDE_TAG in self.__db_[NETLIST_TAG]:
            return self.__db_[NETLIST_TAG][NETLIST_EXCLUDE_TAG]
        return []

    # check if the given nlist file should be excluded
    def netlist_file_to_exclude(self, nlist_file):
        self.__check_valid()
        if NETLIST_EXCLUDE_TAG in self.__db_[NETLIST_TAG]:
            for exclude_fname in self.__db_[NETLIST_TAG][NETLIST_EXCLUDE_TAG]:
                if re.search(exclude_fname, nlist_file):
                    return True
        return False

    def netlist_link_path(self):
        self.__check_valid()
        if NETLIST_LINKPATH_TAG in self.__db_[NETLIST_TAG]:
            return self.__db_[NETLIST_TAG][NETLIST_LINKPATH_TAG]
        else:
            return []

    # get the root of netlist files
    def spef_root(self):
        self.__check_valid()
        return self.__db_[RCPARASITICS_TAG][RCPARASITICS_ROOT_TAG]

    # Get the report area tasks
    def report_area_tasks(self):
        self.__check_valid()
        if REPORTAREA_TAG in self.__db_.keys():
            return range(len(self.__db_[REPORTAREA_TAG]))
        return range(0)

    # Get the name of a report area task
    def report_area_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTAREA_TAG][task_idx][REPORTAREA_NAME_TAG]

    # Get the design name for a given report area task
    def report_area_current_design(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTAREA_TAG][task_idx][REPORTAREA_CURRENTDESIGN_TAG]

    # Get the report file for a given report area task
    def report_area_report_file(self, task_idx):
        self.__check_valid()
        fname = os.path.join(
            os.getcwd(), self.__db_[REPORTAREA_TAG][task_idx][REPORTAREA_REPORTFILE_TAG]
        )
        fname = fname.replace(CURRENT_DESIGN_KEYWORD, self.report_area_current_design(task_idx))
        return fname

    # Get the report file for a given report timing task
    def report_area_remove_time_stamp(self, task_idx):
        self.__check_valid()
        if REPORTAREA_REMOVETIMESTAMP_TAG in self.__db_[REPORTAREA_TAG][task_idx]:
            return self.__db_[REPORTAREA_TAG][task_idx][REPORTAREA_REMOVETIMESTAMP_TAG]
        return True

    # Get the report power tasks
    def report_power_tasks(self):
        self.__check_valid()
        if REPORTPOWER_TAG in self.__db_.keys():
            return range(len(self.__db_[REPORTPOWER_TAG]))
        return range(0)

    # Get the name of a report power task
    def report_benchmark_timing_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_NAME_TAG]

    # Get the name of a report power task
    def report_power_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_NAME_TAG]

    # get the list of design name based on which report power will be performed
    def report_benchmark_timing_designs(self, task_idx):
        self.__check_valid()
        if REPORTBMTIMING_DESIGN_TAG not in self.__db_[REPORTBMTIMING_TAG][task_idx]:
            raise Exception(
                f"Missing required syntax '{REPORTBMTIMING_DESIGN_TAG}' for report benchmark timing task '{self.report_benchmark_timing_task_name(task_idx)}'!"
            )
        # Check each item and parse external file if required
        num_designs = 0
        for curr_design in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_DESIGN_TAG]:
            if curr_design.startswith(DESIGN_EXT_FILE_TAG):
                yaml_filename = curr_design[len(DESIGN_EXT_FILE_TAG) :]
                with open(yaml_filename, "r") as stream:
                    try:
                        ext_designs = yaml.load(stream, Loader=yaml.FullLoader)
                        # Do not care the root name, only care the list under each root
                        for curr_entry in ext_designs.keys():
                            num_designs += len(ext_designs[curr_entry])
                    except yaml.YAMLError as exc:
                        logging.error(exc)
            else:
                num_designs += 1
        return range(num_designs)

    # get the list of design name based on which report power will be performed
    def report_power_designs(self, task_idx):
        self.__check_valid()
        if REPORTPOWER_DESIGN_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            raise Exception(
                f"Missing required syntax '{REPORTPOWER_DESIGN_TAG}' for report power task '{self.report_power_task_name(task_idx)}'!"
            )
        # Check each item and parse external file if required
        num_designs = 0
        for curr_design in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_DESIGN_TAG]:
            if curr_design.startswith(DESIGN_EXT_FILE_TAG):
                yaml_filename = curr_design[len(DESIGN_EXT_FILE_TAG) :]
                with open(yaml_filename, "r") as stream:
                    try:
                        ext_designs = yaml.load(stream, Loader=yaml.FullLoader)
                        # Do not care the root name, only care the list under each root
                        for curr_entry in ext_designs.keys():
                            num_designs += len(ext_designs[curr_entry])
                    except yaml.YAMLError as exc:
                        logging.error(exc)
            else:
                num_designs += 1
        return range(num_designs)

    # Get the name of a report power task
    def report_benchmark_timing_design_name(self, task_idx, design_idx):
        self.__check_valid()
        if design_idx in self.report_benchmark_timing_designs(task_idx):
            # Check each item and parse external file if required
            curr_design_idx = 0
            for curr_design in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_DESIGN_TAG]:
                if curr_design.startswith(DESIGN_EXT_FILE_TAG):
                    yaml_filename = curr_design[len(DESIGN_EXT_FILE_TAG) :]
                    with open(yaml_filename, "r") as stream:
                        try:
                            ext_designs = yaml.load(stream, Loader=yaml.FullLoader)
                            # Do not care the root name, only care the list under each root
                            for curr_entry in ext_designs.keys():
                                for curr_design_name in ext_designs[curr_entry]:
                                    if curr_design_idx == design_idx:
                                        return curr_design_name
                                    curr_design_idx += 1
                        except yaml.YAMLError as exc:
                            logging.error(exc)
                else:
                    if curr_design_idx == design_idx:
                        return curr_design
                    curr_design_idx += 1
        raise Exception(
            f"Design index '{design_idx}' is out of range [0, {len(self.report_benchmark_timing_designs(task_idx))})!"
        )

    # Get the name of a report power task
    def report_power_design_name(self, task_idx, design_idx):
        self.__check_valid()
        if design_idx in self.report_power_designs(task_idx):
            # Check each item and parse external file if required
            curr_design_idx = 0
            for curr_design in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_DESIGN_TAG]:
                if curr_design.startswith(DESIGN_EXT_FILE_TAG):
                    yaml_filename = curr_design[len(DESIGN_EXT_FILE_TAG) :]
                    with open(yaml_filename, "r") as stream:
                        try:
                            ext_designs = yaml.load(stream, Loader=yaml.FullLoader)
                            # Do not care the root name, only care the list under each root
                            for curr_entry in ext_designs.keys():
                                for curr_design_name in ext_designs[curr_entry]:
                                    if curr_design_idx == design_idx:
                                        return curr_design_name
                                    curr_design_idx += 1
                        except yaml.YAMLError as exc:
                            logging.error(exc)
                else:
                    if curr_design_idx == design_idx:
                        return curr_design
                    curr_design_idx += 1
        raise Exception(
            f"Design index '{design_idx}' is out of range [0, {len(self.report_power_designs(task_idx))})!"
        )

    def get_power_histogram_type(self, task_idx):
        histogram_type = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_HISTOGRAM_TAG][
            POWERSUMMARY_DATA_TYPE
        ]
        return histogram_type

    def get_power_histogram_type_hierachy_level(self, task_idx):
        histogram_type_hierachy_level = self.__db_[POWERSUMMARY_TAG][task_idx][
            POWERSUMMARY_HISTOGRAM_TAG
        ][POWERSUMMARY_HISTOGRAM_HIERACHY_LEVEL_TAG]
        return histogram_type_hierachy_level

    def get_power_distribution_type(self, task_idx):
        distribution_type = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_DISTRIBUTION_TAG][
            POWERSUMMARY_DATA_TYPE
        ]
        return distribution_type

    def get_power_distribution_type_hierachy_level(self, task_idx):
        distribution_type_hierachy_level = self.__db_[POWERSUMMARY_TAG][task_idx][
            POWERSUMMARY_DISTRIBUTION_TAG
        ][POWERSUMMARY_DISTRIBUTION_HIERACHY_LEVEL_TAG]
        return distribution_type_hierachy_level

    def get_power_csv_type(self, task_idx):
        csv_type = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_CSV_TAG][
            POWERSUMMARY_CSV_DATA_TYPE
        ]
        return csv_type

    def get_power_csv_type_hierachy_level(self, task_idx):
        csv_type_hierachy_level = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_CSV_TAG][
            POWERSUMMARY_CSV_HIERACHY_LEVEL_TAG
        ]
        return csv_type_hierachy_level

    # Get the variables of a step of a pd task
    def report_power_variables(self, task_idx):
        self.__check_valid()
        if REPORTPOWER_VARIABLE_TAG in self.__db_[REPORTPOWER_TAG][task_idx]:
            return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_VARIABLE_TAG].keys()
        return []

    # Get the variables of a step of a pd task
    def report_power_variable_value(self, task_idx, design_idx, var_name):
        self.__check_valid()
        if var_name not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_VARIABLE_TAG]:
            raise Exception(f"Invalid variable name '{var_name}' which is not defined in the list!")
        fname = self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_VARIABLE_TAG][var_name]
        fname = fname.replace(
            CURRENT_DESIGN_KEYWORD, self.report_power_design_name(task_idx, design_idx)
        )
        return fname

    # Get the variables of a step of a pd task
    def report_power_appvars(self, task_idx):
        self.__check_valid()
        if REPORTPOWER_APPVAR_TAG in self.__db_[REPORTPOWER_TAG][task_idx]:
            return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_APPVAR_TAG].keys()
        return []

    # Get the variables of a step of a pd task
    def report_power_appvar_value(self, task_idx, design_idx, var_name):
        self.__check_valid()
        if var_name not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_APPVAR_TAG]:
            raise Exception(f"Invalid appvar name '{var_name}' which is not defined in the list!")
        fname = self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_APPVAR_TAG][var_name]
        fname = fname.replace(
            CURRENT_DESIGN_KEYWORD, self.report_power_design_name(task_idx, design_idx)
        )
        return fname

    # Get the analysis method of a report power task
    def report_power_method(self, task_idx):
        self.__check_valid()
        if REPORTPOWER_METHOD_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            raise Exception(
                f"Missing required syntax '{REPORTPOWER_METHOD_TAG}' for report power task '{self.report_power_task_name(task_idx)}'!"
            )
        method = self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_METHOD_TAG]
        # Sanity check
        if method != POWER_ANALYSIS_TIMEBASED and method != POWER_ANALYSIS_AVG:
            raise Exception(
                f"Invalid type of method '{method}' for report power task '{self.report_power_task_name(task_idx)}'! Expect [ {POWER_ANALYSIS_TIMEBASED} | {POWER_ANALYSIS_AVG} ]!"
            )
        return method

    # Get the analysis method of a report power task
    def report_benchmark_timing_require_bitstream(self, task_idx):
        self.__check_valid()
        return REPORTBMTIMING_BITSTREAM_TAG in self.__db_[REPORTBMTIMING_TAG][task_idx]

    # Get the analysis method of a report power task
    def report_power_require_bitstream(self, task_idx):
        self.__check_valid()
        return REPORTPOWER_BITSTREAM_TAG in self.__db_[REPORTPOWER_TAG][task_idx]

    # get the activity file based on which report power will be performed
    def report_benchmark_timing_benchmark(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_BENCHMARK_TAG]

    # get the activity file based on which report power will be performed
    def report_power_benchmark(self, task_idx):
        self.__check_valid()
        # Required syntax when time-based method is selected
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_BENCHMARK_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]
        ):
            raise Exception(
                "Benchmark is not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if REPORTPOWER_BENCHMARK_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_BENCHMARK_TAG]

    # get the activity file based on which report power will be performed
    def report_power_activity_type(self, task_idx):
        self.__check_valid()
        # Required syntax when time-based method is selected
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]
        ):
            raise Exception(
                "Switching activity files are not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_TYPE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            raise Exception(
                "Activity file type is not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if (
            REPORTPOWER_ACTIVITY_TYPE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            return ""
        return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG][
            REPORTPOWER_ACTIVITY_TYPE_TAG
        ]

    # get the activity file based on which report power will be performed
    def report_power_activity_file(self, task_idx, design_idx):
        self.__check_valid()
        # Required syntax when time-based method is selected
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]
        ):
            raise Exception(
                "Switching activity files are not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_FILE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            raise Exception(
                "Activity file is not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if (
            REPORTPOWER_ACTIVITY_FILE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            return ""
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG][
                REPORTPOWER_ACTIVITY_FILE_TAG
            ],
        )
        return self.__report_power_replace_reserved_words(fname, task_idx, design_idx)

    # get the activity file based on which report power will be performed
    def report_power_activity_strip_path(self, task_idx, design_idx):
        self.__check_valid()
        # Required syntax when time-based method is selected
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]
        ):
            raise Exception(
                "Switching activity files are not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if REPORTPOWER_ACTIVITY_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        if (
            self.report_power_method(task_idx) == POWER_ANALYSIS_TIMEBASED
            and REPORTPOWER_ACTIVITY_STRIPPATH_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            raise Exception(
                "Activity strip path is not defined, which is required when time-based analysis method is selected for task '{self.report_power_task_name(task_id)}'"
            )
        if (
            REPORTPOWER_ACTIVITY_STRIPPATH_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG]
        ):
            return ""
        fname = self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_ACTIVITY_TAG][
            REPORTPOWER_ACTIVITY_STRIPPATH_TAG
        ]
        return self.__report_power_replace_reserved_words(fname, task_idx, design_idx)

    # get the bitstream file based on which report powwer will be performed
    def report_benchmark_timing_bitstream_base_file(self, task_idx, design_idx):
        self.__check_valid()
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_BITSTREAM_TAG][
                REPORTBMTIMING_BITSTREAM_BASE_TAG
            ],
        )
        return self.__report_benchmark_timing_replace_reserved_words(fname, task_idx, design_idx)

    # get the bitstream file based on which report powwer will be performed
    def report_benchmark_timing_bitstream_value_file(self, task_idx, design_idx):
        self.__check_valid()
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_BITSTREAM_TAG][
                REPORTBMTIMING_BITSTREAM_VALUE_TAG
            ],
        )
        return self.__report_benchmark_timing_replace_reserved_words(fname, task_idx, design_idx)

    # get the bitstream file based on which report powwer will be performed
    def report_power_bitstream_base_file(self, task_idx, design_idx):
        self.__check_valid()
        # Return an empty file name if not defined
        if REPORTPOWER_BITSTREAM_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        if (
            REPORTPOWER_BITSTREAM_BASE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_BITSTREAM_TAG]
        ):
            raise Exception(
                "Bitstream base file is not defined, which is required when tag '{REPORTPOWER_BITSTREAM_TAG}' is specified for task '{self.report_power_task_name(task_id)}'"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_BITSTREAM_TAG][
                REPORTPOWER_BITSTREAM_BASE_TAG
            ],
        )
        return self.__report_power_replace_reserved_words(fname, task_idx, design_idx)

    # get the bitstream file based on which report powwer will be performed
    def report_power_bitstream_value_file(self, task_idx, design_idx):
        self.__check_valid()
        # Return an empty file name if not defined
        if REPORTPOWER_BITSTREAM_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return ""
        if (
            REPORTPOWER_BITSTREAM_VALUE_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_BITSTREAM_TAG]
        ):
            raise Exception(
                "Bitstream value file is not defined, which is required when tag '{REPORTPOWER_BITSTREAM_TAG}' is specified for task '{self.report_power_task_name(task_id)}'"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_BITSTREAM_TAG][
                REPORTPOWER_BITSTREAM_VALUE_TAG
            ],
        )
        return self.__report_power_replace_reserved_words(fname, task_idx, design_idx)

    # Get the sdc file to be pre-loaded brefore running actual report_power for a given report power task
    def report_benchmark_timing_sdc(self, task_idx):
        self.__check_valid()
        sdc_list = []
        if REPORTBMTIMING_SDC_TAG not in self.__db_[REPORTBMTIMING_TAG][task_idx]:
            return sdc_list
        if self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_SDC_TAG]:
            for sdc_f in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_SDC_TAG]:
                sdc_list.append(os.path.join(os.getcwd(), sdc_f))
        return sdc_list

    # Get the sdc file to be pre-loaded brefore running actual report_power for a given report power task
    def report_power_sdc(self, task_idx):
        self.__check_valid()
        sdc_list = []
        if REPORTPOWER_SDC_TAG not in self.__db_[REPORTPOWER_TAG][task_idx]:
            return sdc_list
        if self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_SDC_TAG]:
            for sdc_f in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_SDC_TAG]:
                sdc_list.append(os.path.join(os.getcwd(), sdc_f))
        return sdc_list

    # Return the list of unique index of reports defined
    def report_benchmark_timing_reports(self, task_idx):
        self.__check_valid()
        if REPORTBMTIMING_REPORT_TAG in self.__db_[REPORTBMTIMING_TAG][task_idx]:
            return range(len(self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG]))

        return range(0)

    # Return the list of unique index of reports defined
    def report_power_reports(self, task_idx):
        self.__check_valid()
        if REPORTPOWER_REPORT_TAG in self.__db_[REPORTPOWER_TAG][task_idx]:
            return range(len(self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG]))

        return range(0)

    # Get the save data file of a step of a pd task
    def report_benchmark_timing_report_name(self, task_idx, report_idx):
        self.__check_valid()
        return self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx][
            REPORTBMTIMING_REPORT_NAME_TAG
        ]

    # Get the save data file of a step of a pd task
    def report_power_report_name(self, task_idx, report_idx):
        self.__check_valid()
        return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx][
            REPORTPOWER_REPORT_NAME_TAG
        ]

    # get the path to generate power report
    def report_benchmark_timing_report_path(self, task_idx, design_idx, report_idx):
        self.__check_valid()
        if (
            REPORTBMTIMING_REPORT_PATH_TAG
            not in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx]
        ):
            raise Exception(
                f"Missing required syntax '{REPORTBMTIMING_REPORT_PATH_TAG}' for report name '{self.report_benchmark_timing_report_name(task_idx, report_idx)}' of report benchmark timing task '{self.report_benchmark_timing_task_name(task_idx)}'!"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx][
                REPORTBMTIMING_REPORT_PATH_TAG
            ],
        )
        return self.__report_benchmark_timing_replace_reserved_words(fname, task_idx, design_idx)

    # get the path to generate power report
    def report_power_report_path(self, task_idx, design_idx, report_idx):
        self.__check_valid()
        if (
            REPORTPOWER_REPORT_PATH_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx]
        ):
            raise Exception(
                f"Missing required syntax '{REPORTPOWER_REPORT_PATH_TAG}' for report name '{self.report_power_report_name(task_idx, report_idx)}' of report power task '{self.report_power_task_name(task_idx)}'!"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx][
                REPORTPOWER_REPORT_PATH_TAG
            ],
        )
        return self.__report_power_replace_reserved_words(fname, task_idx, design_idx)

    # Get the save data type from a given template name
    def report_benchmark_timing_report_command(self, task_idx, design_idx, report_idx):
        self.__check_valid()
        cmds = []
        if (
            REPORTBMTIMING_REPORT_COMMAND_TAG
            not in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx]
        ):
            raise Exception(
                f"Missing required syntax '{REPORTBMTIMING_REPORT_COMMAND_TAG}' for report name '{self.report_benchmark_timing_report_name(task_idx, report_idx)}' of report benchmark timing task '{self.report_benchmark_timing_task_name(task_idx)}'!"
            )
        for cmd in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx][
            REPORTBMTIMING_REPORT_COMMAND_TAG
        ]:
            cmd = cmd.replace(
                CURRENT_DESIGN_KEYWORD,
                self.report_benchmark_timing_design_name(task_idx, design_idx),
            )
            cmds.append(cmd)
        return cmds

    # Get the save data type from a given template name
    def report_power_report_command(self, task_idx, design_idx, report_idx):
        self.__check_valid()
        cmds = []
        if (
            REPORTPOWER_REPORT_COMMAND_TAG
            not in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx]
        ):
            raise Exception(
                f"Missing required syntax '{REPORTPOWER_REPORT_COMMAND_TAG}' for report name '{self.report_power_report_name(task_idx, report_idx)}' of report power task '{self.report_power_task_name(task_idx)}'!"
            )
        for cmd in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx][
            REPORTPOWER_REPORT_COMMAND_TAG
        ]:
            cmd = cmd.replace(
                CURRENT_DESIGN_KEYWORD, self.report_power_design_name(task_idx, design_idx)
            )
            cmds.append(cmd)
        return cmds

    # Get the report file for a given report timing task
    def report_benchmark_timing_report_remove_time_stamp(self, task_idx, report_idx):
        self.__check_valid()
        if (
            REPORTBMTIMING_REPORT_REMOVETIMESTAMP_TAG
            in self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx]
        ):
            return self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_REPORT_TAG][report_idx][
                REPORTPOWER_REPORT_REMOVETIMESTAMP_TAG
            ]
        return True

    # Get the report file for a given report timing task
    def report_power_report_remove_time_stamp(self, task_idx, report_idx):
        self.__check_valid()
        if (
            REPORTPOWER_REPORT_REMOVETIMESTAMP_TAG
            in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx]
        ):
            return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_REPORT_TAG][report_idx][
                REPORTPOWER_REPORT_REMOVETIMESTAMP_TAG
            ]
        return True

    # Get the report fabric timing task names
    def report_benchmark_timing_tasks(self):
        self.__check_valid()
        if REPORTBMTIMING_TAG in self.__db_.keys():
            return range(len(self.__db_[REPORTBMTIMING_TAG]))
        return range(0)

    # Get the report fabric timing task names
    def report_timing_tasks(self):
        self.__check_valid()
        if REPORTTIMING_TAG in self.__db_.keys():
            return range(len(self.__db_[REPORTTIMING_TAG]))
        return range(0)

    # Get the report fabric power task names
    def report_power_tasks(self):
        self.__check_valid()
        if REPORTPOWER_TAG in self.__db_.keys():
            return range(len(self.__db_[REPORTPOWER_TAG]))
        return range(0)

    # Get the name of a report timing task
    def find_report_timing_task_by_name(self, task_name):
        self.__check_valid()
        for task_idx in self.report_timing_tasks():
            curr_task_name = self.report_timing_task_name(task_idx)
            if curr_task_name == task_name:
                return task_idx
        return len(self.__db_[REPORTTIMING_TAG])

    # Get the name of a report timing task
    def find_report_benchmark_timing_task_by_name(self, task_name):
        self.__check_valid()
        for task_idx in self.report_benchmark_timing_tasks():
            curr_task_name = self.report_benchmark_timing_task_name(task_idx)
            if curr_task_name == task_name:
                return task_idx
        return len(self.__db_[REPORTBMTIMING_TAG])

    # Get the name of a report timing task
    def report_timing_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_NAME_TAG]

    # Get the design name for a given report timing task
    def report_timing_designs(self, task_idx):
        self.__check_valid()
        if REPORTTIMING_CURRENTDESIGN_TAG in self.__db_[REPORTTIMING_TAG][task_idx]:
            return range(
                len(self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CURRENTDESIGN_TAG])
            )
        raise Exception(
            f"Required syntax {REPORTTIMING_CURRENTDESIGN_TAG} is not defined under report timing task {self.report_timing_task_name(task_idx)}"
        )

    # Get the design name for a given report timing task
    def report_timing_current_design(self, task_idx, design_idx):
        self.__check_valid()
        if design_idx in self.report_timing_designs(task_idx):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CURRENTDESIGN_TAG][
                design_idx
            ]
        raise Exception(
            f"Design index '{design_idx}' is out of range [0, {len(self.report_timing_designs(task_idx))})!"
        )

    # Get the design name for a given report power task
    def report_benchmark_timing_current_design(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTBMTIMING_TAG][task_idx][REPORTBMTIMING_DESIGN_TAG]

    # Get the design name for a given report power task
    def report_power_current_design(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_CURRENTDESIGN_TAG]

    # Check if separated timing report files are needed for each design
    def report_timing_require_separate_report_file(self, task_idx):
        self.__check_valid()
        return (
            CURRENT_DESIGN_KEYWORD
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_REPORTFILE_TAG]
        )

    # Get the report file for a given report timing task
    def report_timing_report_file(self, task_idx, design_idx):
        self.__check_valid()
        fname = os.path.join(
            os.getcwd(), self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_REPORTFILE_TAG]
        )
        fname = fname.replace(
            CURRENT_DESIGN_KEYWORD, self.report_timing_current_design(task_idx, design_idx)
        )
        fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
        fname = fname.replace(CURRENT_TASK_NAME_KEYWORD, self.report_timing_task_name(task_idx))
        return fname

    # Get the report file for a given report timing task name
    def find_report_timing_report_files(self, task_name):
        self.__check_valid()
        fnames = []
        for task_idx in self.report_timing_tasks():
            curr_task_name = self.report_timing_task_name(task_idx)
            if curr_task_name == task_name:
                for design_idx in self.report_timing_designs(task_idx):
                    fnames.append(self.report_timing_report_file(task_idx, design_idx))
        return fnames

    # Get report power task design name
    def get_power_report_design_name(self, task_idx):
        power_report_design_name_list = []
        for curr_design in self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_DESIGN_TAG]:
            if curr_design.startswith(DESIGN_EXT_FILE_TAG):
                yaml_filename = curr_design[len(DESIGN_EXT_FILE_TAG) :]
                with open(yaml_filename, "r") as stream:
                    try:
                        ext_designs = yaml.load(stream, Loader=yaml.FullLoader)
                        for key, value in ext_designs.items():
                            power_report_design_name_list = value

                        return power_report_design_name_list
                    except yaml.YAMLError as exc:
                        logging.error(exc)

    # Get the report file for a given report power task name
    def find_report_benchmark_timing_task_index(self, task_name):
        self.__check_valid()
        fname_list = []
        if len(task_name.split(".")) != 3:
            # Throw an exception when the format is not <task_name>.<design_name>.<report_name>
            raise ValueError("The format is not <task_name>.<design_name>.<report_name>.")
        for task_idx in self.report_benchmark_timing_tasks():

            curr_task_name = self.report_benchmark_timing_task_name(task_idx)
            single_design_name = task_name.split(".")[-2]

            if curr_task_name == task_name.split(".")[0]:
                return task_idx

        return range(len(self.__db_[REPORTBMTIMING_TAG]))

    # Get the report file for a given report power task name
    def find_report_benchmark_timing_report_file(self, task_name):
        self.__check_valid()
        fname_list = []
        if len(task_name.split(".")) != 3:
            # Throw an exception when the format is not <task_name>.<design_name>.<report_name>
            raise ValueError(
                f"The format '{task_name}' is not <task_name>.<design_name>.<report_name>"
            )
        for task_idx in self.report_benchmark_timing_tasks():

            curr_task_name = self.report_benchmark_timing_task_name(task_idx)
            single_design_name = task_name.split(".")[-2]

            if curr_task_name == task_name.split(".")[0]:

                for report_name_id in self.report_benchmark_timing_reports(task_idx):
                    if task_name.split(".")[-1] == self.report_benchmark_timing_report_name(
                        task_idx, report_name_id
                    ):
                        for design_idx in self.report_benchmark_timing_designs(task_idx):
                            fname = os.path.join(
                                os.getcwd(),
                                self.report_benchmark_timing_report_path(
                                    task_idx, design_idx, report_name_id
                                ),
                            )
                            fname = fname.replace(CURRENT_DESIGN_KEYWORD, single_design_name)
                            fname_list.append(fname)
                return fname_list
        return ""

    # Get the report file for a given report power task name
    def find_report_power_report_file(self, task_name, task_id):
        self.__check_valid()
        fname_list = []
        if len(task_name.split(".")) != 3:
            # Throw an exception when the format is not <task_name>.<design_name>.<report_name>
            raise ValueError("The format is not <task_name>.<design_name>.<report_name>.")
        for task_idx in self.report_power_tasks():

            curr_task_name = self.report_power_task_name(task_idx)
            single_design_name = task_name.split(".")[-2]

            if curr_task_name == task_name.split(".")[0]:

                for report_name_id in self.report_power_reports(task_idx):
                    if task_name.split(".")[-1] == self.report_power_report_name(
                        task_idx, report_name_id
                    ):
                        for design_idx in self.report_power_designs(task_idx):
                            fname = os.path.join(
                                os.getcwd(),
                                self.report_power_report_path(task_idx, design_idx, report_name_id),
                            )
                            # fname = fname.replace(CURRENT_TASK_NAME_KEYWORD,self.__db_[REPORTPOWER_TAG][task_idx][REPORTPOWER_NAME_TAG])
                            fname = fname.replace(CURRENT_DESIGN_KEYWORD, single_design_name)
                            fname_list.append(fname)
                return fname_list
        return ""

    # Get the report file for a given report timing task
    def report_timing_remove_time_stamp(self, task_idx):
        self.__check_valid()
        if REPORTTIMING_REMOVETIMESTAMP_TAG in self.__db_[REPORTTIMING_TAG][task_idx]:
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_REMOVETIMESTAMP_TAG]
        return True

    def report_timing_contain_timing_path(self, task_idx):
        self.__check_valid()
        return REPORTTIMING_PATH_TAG in self.__db_[REPORTTIMING_TAG][task_idx]

    def report_timing_contain_custom_commands(self, task_idx):
        self.__check_valid()
        return REPORTTIMING_CUSTOM_COMMANDS_TAG in self.__db_[REPORTTIMING_TAG][task_idx]

    def report_timing_custom_commands(self, task_idx):
        self.__check_valid()
        return range(len(self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG]))

    def report_timing_custom_command(self, task_idx, dsgn_idx, cmd_idx):
        self.__check_valid()
        # TODO: Check valid command index
        if cmd_idx not in self.report_timing_custom_commands(task_idx):
            raise Exception(
                f"Custom command index '{cmd_idx}' is not valid custom commands under report timing task '{self.report_timing_task_name(task_id)}'. Expect [0, {len(self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG]) - 1}]"
            )
        if (
            REPORTTIMING_CUSTOM_COMMANDS_COMMAND_TAG
            not in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG][cmd_idx]
        ):
            raise Exception(
                f"Require syntax {REPORTTIMING_CUSTOM_COMMANDS_COMMAND_TAG} is not defined for custom commands under report timing task '{self.report_timing_task_name(task_id)}'"
            )

        ret = self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG][cmd_idx][
            REPORTTIMING_CUSTOM_COMMANDS_COMMAND_TAG
        ]
        ret = self.__report_timing_replace_reserved_words(ret, task_idx, dsgn_idx)
        return ret

    def report_timing_custom_command_report(self, task_idx, dsgn_idx, cmd_idx):
        self.__check_valid()
        # TODO: Check valid command index
        if cmd_idx not in self.report_timing_custom_commands(task_idx):
            raise Exception(
                f"Custom command index '{cmd_idx}' is not valid custom commands under report timing task '{self.report_timing_task_name(task_id)}'. Expect [0, {len(self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG]) - 1}]"
            )
        if (
            REPORTTIMING_CUSTOM_COMMANDS_REPORT_TAG
            not in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG][cmd_idx]
        ):
            raise Exception(
                f"Require syntax {REPORTTIMING_CUSTOM_COMMANDS_REPORT_TAG} is not defined for custom commands under report timing task '{self.report_timing_task_name(task_id)}'"
            )
        ret = self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_CUSTOM_COMMANDS_TAG][cmd_idx][
            REPORTTIMING_CUSTOM_COMMANDS_REPORT_TAG
        ]
        ret = self.__report_timing_replace_reserved_words(ret, task_idx, dsgn_idx)
        ret = os.path.join(os.getcwd(), ret)
        return ret

    # Get the from-pin for a given report timing task
    def report_timing_from_pin(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_FROMPIN_TAG
        ]

    # Get the to-pin for a given report timing task
    def report_timing_to_pin(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_TOPIN_TAG
        ]

    # Get the from-edge for a given report timing task
    def report_timing_from_edge(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_FROMEDGE_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_FROMEDGE_TAG
            ]
        return DEFAULT_PATH_EDGE

    # Get the to-edge for a given report timing task
    def report_timing_to_edge(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_TOEDGE_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_TOEDGE_TAG
            ]
        return DEFAULT_PATH_EDGE

    # Get the through-pin for a given report timing task
    def report_timing_through_pin(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_THROUGHPIN_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_THROUGHPIN_TAG
            ]
        # Nothing found, return an empty list
        return []

    # Get the maximum delay to be set for a given timing path defined under a report timing task
    def report_timing_max_delay(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_MAXDELAY_TAG
        ]

    # Get the minimum delay to be set for a given timing path defined under a report timing task
    def report_timing_min_delay(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_MINDELAY_TAG
        ]

    # Get the analysis method of a report power task
    def report_timing_require_bitstream(self, task_idx):
        self.__check_valid()
        return REPORTTIMING_BITSTREAM_TAG in self.__db_[REPORTTIMING_TAG][task_idx]

    # get the bitstream file based on which report timing will be performed
    def report_timing_bitstream_base_file(self, task_idx):
        self.__check_valid()
        # Return an empty file name if not defined
        if REPORTTIMING_BITSTREAM_TAG not in self.__db_[REPORTTIMING_TAG][task_idx]:
            return ""
        if (
            REPORTTIMING_BITSTREAM_BASE_TAG
            not in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_BITSTREAM_TAG]
        ):
            raise Exception(
                "Bitstream base file is not defined, which is required when tag '{REPORTTIMING_BITSTREAM_TAG}' is specified for task '{self.report_timing_task_name(task_id)}'"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_BITSTREAM_TAG][
                REPORTTIMING_BITSTREAM_BASE_TAG
            ],
        )
        return fname

    # get the bitstream file based on which report timing will be performed
    def report_timing_bitstream_value_file(self, task_idx):
        self.__check_valid()
        # Return an empty file name if not defined
        if REPORTTIMING_BITSTREAM_TAG not in self.__db_[REPORTTIMING_TAG][task_idx]:
            return ""
        if (
            REPORTTIMING_BITSTREAM_VALUE_TAG
            not in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_BITSTREAM_TAG]
        ):
            raise Exception(
                "Bitstream value file is not defined, which is required when tag '{REPORTTIMING_BITSTREAM_TAG}' is specified for task '{self.report_timing_task_name(task_id)}'"
            )
        fname = os.path.join(
            os.getcwd(),
            self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_BITSTREAM_TAG][
                REPORTTIMING_BITSTREAM_VALUE_TAG
            ],
        )
        return fname

    # Get the sdc file to be pre-loaded brefore running actual report_timing for a given report timing task
    def report_timing_sdc(self, task_idx):
        self.__check_valid()
        sdc_list = []
        if self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_SDC_TAG]:
            for sdc_f in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_SDC_TAG]:
                sdc_list.append(os.path.join(os.getcwd(), sdc_f))
        return sdc_list

    # Get the delay type for a given report timing task
    def report_timing_delay_type(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_DELAYTYPE_TAG
        ]

    # Get the delay type for a given report timing task
    def report_timing_nworst(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_NWORST_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_NWORST_TAG
            ]
        # return a default value
        return 1

    # Get the delay type for a given report timing task
    def report_timing_max_paths(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_MAXPATHS_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_MAXPATHS_TAG
            ]
        # return a default value
        return 1

    # Get the clock group for a given report timing task
    def report_timing_clock_group(self, task_idx):
        self.__check_valid()
        return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
            REPORTTIMING_PATH_CLOCKGROUP_TAG
        ]

    # Get if the report timing should include all the path-related details
    def report_timing_show_details(self, task_idx):
        self.__check_valid()
        if (
            REPORTTIMING_PATH_SHOWDETAILS_TAG
            in self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG]
        ):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_PATH_TAG][
                REPORTTIMING_PATH_SHOWDETAILS_TAG
            ]
        return True

    # Get if the report timing should save a session
    def report_timing_save_session(self, task_idx):
        self.__check_valid()
        if REPORTTIMING_SAVESESSION_TAG in self.__db_[REPORTTIMING_TAG][task_idx]:
            return True
        return False

    # Get if the report timing should include all the path-related details
    def report_timing_session_name(self, task_idx):
        self.__check_valid()
        if self.report_timing_save_session(task_idx):
            return self.__db_[REPORTTIMING_TAG][task_idx][REPORTTIMING_SAVESESSION_TAG]
        return ""

    # Get the timing summary tasks
    def timing_summary_tasks(self):
        self.__check_valid()
        if TIMINGSUMMARY_TAG in self.__db_.keys():

            return range(len(self.__db_[TIMINGSUMMARY_TAG]))
        return range(0)

    # Get the power summary tasks
    def power_summary_tasks(self):
        self.__check_valid()
        if POWERSUMMARY_TAG in self.__db_.keys():
            return range(len(self.__db_[POWERSUMMARY_TAG]))

        return range(0)

    # Get the name of a report timing task
    def timing_summary_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]

    # Get the name of a report power task
    def power_summary_task_name(self, task_idx):
        self.__check_valid()
        return self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_NAME_TAG]

    # Get the name of a report timing task
    def timing_summary_allow_unconstrained_path(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_REPORTPARSER_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_REPORTPARSER_ALLOWUNCONSTDPATH_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_REPORTPARSER_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_REPORTPARSER_TAG][
                    TIMINGSUMMARY_REPORTPARSER_ALLOWUNCONSTDPATH_TAG
                ]
        return False

    # Get the name of a report timing task
    def timing_summary_table(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_DISTR_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_DISTR_TABLE_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG]
            ):
                fname = self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG][
                    TIMINGSUMMARY_DISTR_TABLE_TAG
                ]
                fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
                return fname
        return ""

    # Get the name of a report timing task
    def timing_summary_histogram(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_DISTR_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_DISTR_HISTO_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG]
            ):
                fname = self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG][
                    TIMINGSUMMARY_DISTR_HISTO_TAG
                ]
                fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
                return fname
        return ""

    # Get the name of a report power task
    def power_summary_histogram(self, task_idx):
        self.__check_valid()
        if POWERSUMMARY_HISTOGRAM_TAG in self.__db_[POWERSUMMARY_TAG][task_idx]:
            fname = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_HISTOGRAM_TAG][
                POWERSUMMARY_HISTOGRAM_NAME_TAG
            ]
            fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
            return fname
        return ""

    # Get the name of a report timing task
    def timing_summary_bar(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_DISTR_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_DISTR_BAR_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG]
            ):
                fname = self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_DISTR_TAG][
                    TIMINGSUMMARY_DISTR_BAR_TAG
                ]
                fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
                return fname
        return ""

    # Get the name of a report timing task
    def timing_summary_yaml(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            fname = self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                TIMINGSUMMARY_YAML_NAME_TAG
            ]
            fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
            return fname
        return ""

    # Get the name of a report timing task
    def timing_summary_append_yaml(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_YAML_APPEND_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                    TIMINGSUMMARY_YAML_APPEND_TAG
                ]
        return False

    # Get the name of a report timing task
    def timing_summary_yaml_variables(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                TIMINGSUMMARY_YAML_VAR_TAG
            ]
        return []

    # Get the name of a report timing task
    def timing_summary_yaml_timing_data(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_YAML_TIMINGDATA_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                    TIMINGSUMMARY_YAML_TIMINGDATA_TAG
                ]
            else:
                raise Exception(
                    f"Missing required syntax '{TIMINGSUMMARY_YAML_TIMINGDATA_TAG}' for timing summary task '{self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]}'!\n"
                )
        # Return a default value
        return ""

    # Get the name of a report timing task
    def timing_summary_yaml_data_type(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_YAML_DATATYPE_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                    TIMINGSUMMARY_YAML_DATATYPE_TAG
                ]
            else:
                raise Exception(
                    f"Missing required syntax '{TIMINGSUMMARY_YAML_DATATYPE_TAG}' for timing summary task '{self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]}'!\n"
                )
        # Return a default value
        return ""

    # Get the name of a report timing task
    def timing_summary_yaml_scale_factor(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_YAML_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_YAML_SCALEFACTOR_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG]
            ):
                return float(
                    self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_YAML_TAG][
                        TIMINGSUMMARY_YAML_SCALEFACTOR_TAG
                    ]
                )
        # Return a default value
        return 1.0

    # Get the name of a report timing task
    def timing_summary_csv(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_CSV_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            fname = self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG][
                TIMINGSUMMARY_CSV_NAME_TAG
            ]
            fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
            return fname
        return ""

    # Get the name of a report power task
    def power_summary_csv(self, task_idx):
        self.__check_valid()
        if POWERSUMMARY_CSV_TAG in self.__db_[POWERSUMMARY_TAG][task_idx]:
            fname = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_CSV_TAG][
                POWERSUMMARY_CSV_NAME_TAG
            ]
            fname = fname.replace(NETLIST_TYPE_KEYWORD, self.netlist_type())
            return fname
        return ""

    # Get the name of a report power task
    def power_summary_distribution(self, task_idx):
        self.__check_valid()
        if POWERSUMMARY_DISTRIBUTION_TAG in self.__db_[POWERSUMMARY_TAG][task_idx]:
            fname = self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_DISTRIBUTION_TAG][
                POWERSUMMARY_HISTOGRAM_NAME_TAG
            ]
            return fname
        return ""

    # Get the name of a report timing task
    def timing_summary_append_csv(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_CSV_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_CSV_APPEND_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG][
                    TIMINGSUMMARY_CSV_APPEND_TAG
                ]
        return False

    # Get the name of a report timing task
    def timing_summary_csv_variables(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_CSV_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG][
                TIMINGSUMMARY_CSV_VAR_TAG
            ]
        return []

    # Get the name of a report timing task
    def timing_summary_csv_timing_data(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_CSV_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            if (
                TIMINGSUMMARY_CSV_TIMINGDATA_TAG
                in self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG]
            ):
                return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_CSV_TAG][
                    TIMINGSUMMARY_CSV_TIMINGDATA_TAG
                ]
            else:
                raise Exception(
                    f"Missing required syntax '{TIMINGSUMMARY_CSV_TIMINGDATA_TAG}' for timing summary task '{self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]}'!\n"
                )
        # Return a default value
        return ""

    # Get the name of a report timing task
    def timing_summary_report_benchmark_timing_tasks(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_BMTIMINGTASKS_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return range(
                len(self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_BMTIMINGTASKS_TAG])
            )
        elif TIMINGSUMMARY_TIMINGTASKS_TAG not in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            raise Exception(
                f"Missing required syntax '{TIMINGSUMMARY_TIMINGTASKS_TAG}' or '{TIMINGSUMMARY_BMTIMINGTASKS_TAG}' for timing summary task '{self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]}'!\n"
            )
        return range(0)

    # Get the name of a report timing task
    def timing_summary_report_timing_tasks(self, task_idx):
        self.__check_valid()
        if TIMINGSUMMARY_TIMINGTASKS_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return range(
                len(self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_TIMINGTASKS_TAG])
            )
        elif TIMINGSUMMARY_BMTIMINGTASKS_TAG not in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            raise Exception(
                f"Missing required syntax '{TIMINGSUMMARY_TIMINGTASKS_TAG}' or '{TIMINGSUMMARY_BMTIMINGTASKS_TAG}' for timing summary task '{self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_NAME_TAG]}'!\n"
            )
        return range(0)

    # Get the name of a report power task
    def power_summary_report_power_tasks(self, task_idx):
        self.__check_valid()
        if POWERSUMMARY_POWERTASKS_TAG in self.__db_[POWERSUMMARY_TAG][task_idx]:
            return range(len(self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_POWERTASKS_TAG]))
        return range(0)

    # Get the name of a report timing task
    def timing_summary_report_timing_task_name(self, task_idx, ttask_idx):
        self.__check_valid()
        if TIMINGSUMMARY_TIMINGTASKS_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_TIMINGTASKS_TAG][ttask_idx]
        return ""

    # Get the name of a report timing task
    def timing_summary_report_benchmark_timing_task_name(self, task_idx, ttask_idx):
        self.__check_valid()
        if TIMINGSUMMARY_BMTIMINGTASKS_TAG in self.__db_[TIMINGSUMMARY_TAG][task_idx]:
            return self.__db_[TIMINGSUMMARY_TAG][task_idx][TIMINGSUMMARY_BMTIMINGTASKS_TAG][
                ttask_idx
            ]
        return ""

    # Get the name of a report power task
    def power_summary_report_power_task_name(self, task_idx, ttask_idx):
        self.__check_valid()
        if POWERSUMMARY_POWERTASKS_TAG in self.__db_[POWERSUMMARY_TAG][task_idx]:
            return self.__db_[POWERSUMMARY_TAG][task_idx][POWERSUMMARY_POWERTASKS_TAG][ttask_idx]
        return ""

    # Internal method to check if data is valid, throw exeception when invalid. Useful for accessors
    def __check_valid(self):
        if self.__is_dirty_ == True:
            raise Exception("Try to access data when internal data is still dirty. Load data first")

    def is_valid(self):
        return not (self.__is_dirty_)

    # Load data from yaml file
    def load(self, yaml_filename):
        self.__db_ = {}  # Ensure a clean start
        with open(yaml_filename, "r") as stream:
            try:
                self.__db_ = yaml.load(stream, Loader=yaml.FullLoader)
            except yaml.YAMLError as exc:
                logging.error(exc)
        # Validation
        self.__is_dirty_ = False
        if not self.valid_netlist_type(self.netlist_type(), True):
            self.__is_dirty_ = True
            return
        if not self.valid_time_unit(self.time_unit(), True):
            self.__is_dirty_ = True
            return

    # Clear all the data
    def clear(self):
        self.__init__()
