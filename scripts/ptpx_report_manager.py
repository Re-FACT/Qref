import logging
import yaml
import os
import csv
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
import re
from collections import OrderedDict
from matplotlib.ticker import FuncFormatter
import copy
from itertools import zip_longest
import matplotlib.ticker as ticker
from matplotlib.ticker import MaxNLocator

# Constants
INT_POWER_NAME = "Int Power"
SWITCH_POWER_NAME = "Switch Power"
LEAK_POWER_NAME = "Leak Power"
TOTAL_POWER_NAME = "Total Power"
HISTOGRAM_NAME = "histogram"
CSV_NAME = "csv"
DISTRIBUTION_NAME = "distribution"
HISTOGRAM_HIERARCHY_LEVEL = "histogram_hierarchy_level"
DISTRIBUTION_HIERARCHY_LEVEL = "distribution_hierarchy_level"
CSV_HIERARCHY_LEVEL = "csv_hierarchy_level"
specify_keyword = "tile_"
CELL_INTERNAL_POWER = "Internal Power"
CELL_SWITCH_POWER = "Switching Power"
CELL_LEAKAGE_POWER = "Leakage Power"
CELL_TOTAL_POWER = "Total Power"
CELL_NAME = "Cell"
POWER_NAME = "Power"
BY_HIERARCHY_NAME = "by_hierarchy"
BY_CELL_NAME = "by_cell"
HIERARCHY_NAME = "Hierarchy"
flag_sentence = "Power-specific unit information :"
character = "--"
flag_character = "("
tile_flag = "tile_"
mark_flag = "__"

TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH = "allow_unconstrained_path"


# Class of a PTPX report manager
class PtpxReportManager:
    def __init__(self):
        # Internal data
        self.__ptpx_timing_report_names_ = []
        self.__ptpx_timing_report_designs_ = []
        self.__ptpx_timing_report_files_ = []
        self.__ptpx_timing_report_datas_ = []
        self.__ptpx_timing_report_stats_ = []
        self.__ptpx_timing_report_parser_options_ = []

        self.__ptpx_power_report_names_ = []
        self.__ptpx_power_report_files_ = []
        self.__ptpx_power_report_datas_ = []
        self.__ptpx_power_report_stats_ = []
        self.__error_count_ = 0  # Flag it PTPX run is successfully or not
        self.__time_unit_ = 1.0
        # Constants
        self.__TRPT_STARTPOINT_ = "Startpoint: "
        self.__TRPT_ENDPOINT_ = "Endpoint: "
        self.__TRPT_TREQ_ = "data required time"
        self.__TRPT_TARR_ = "data arrival time"
        self.__TRPT_TSLK_ = "slack"
        self.__TRPT_UNCONSTDPATH_ = "(Path is unconstrained)"
        self.__TRPT_DELIM_ = "-"
        # States when parsing a timing report
        self.__TRPT_PARSE_START_ = 0
        self.__TRPT_PARSE_END_ = 1
        self.__TRPT_PARSE_POINT_STAGE1_ = 2
        self.__TRPT_PARSE_POINT_STAGE2_ = 3
        self.__TRPT_PARSE_TDATA_ = 4
        # DB keywords
        self.__TDB_DSGN_ = "design name"
        self.__TDB_STRTP_ = "startpoint"
        self.__TDB_ENDP_ = "endpoint"
        self.__TDB_TREQ_ = "required time"
        self.__TDB_TARR_ = "arrival time"
        self.__TDB_TSLK_ = "slack"
        self.__TDB_SSLK_ = "status"
        self.__TDB_UNCONSTDPATH_SSLK_ = "unconstrained path"
        self.__TDB_MAX_ = "Max"
        self.__TDB_MIN_ = "Min"
        self.__TDB_AVG_ = "Average"

    def set_time_unit(self, val):
        self.__time_unit_ = float(val)

    def timing_report_tasks(self):
        return len(self.__ptpx_timing_report_names_)

    def create_timing_report_task(self, val):
        idx = len(self.__ptpx_timing_report_names_)
        self.__ptpx_timing_report_names_.append(val)
        self.__ptpx_timing_report_files_.append([])
        self.__ptpx_timing_report_designs_.append({})
        self.__ptpx_timing_report_datas_.append([])
        self.__ptpx_timing_report_stats_.append([])
        self.__ptpx_timing_report_parser_options_.append({})
        return idx

    def create_power_report_task(self, val):
        idx = len(self.__ptpx_power_report_names_)
        self.__ptpx_power_report_names_.append(val)
        self.__ptpx_power_report_files_.append([])
        self.__ptpx_power_report_datas_.append([])
        self.__ptpx_power_report_stats_.append([])
        return idx

    def add_timing_report_file_to_task(self, task_idx, design_name, val):
        self.__ptpx_timing_report_files_[task_idx].append(val)
        self.__ptpx_timing_report_designs_[task_idx][val] = design_name

    def set_timing_report_allow_unconstrained_path(self, task_idx, val):
        self.__ptpx_timing_report_parser_options_[task_idx][
            TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH
        ] = val

    def add_power_report_file_to_task(self, task_idx, val):
        self.__ptpx_power_report_files_[task_idx].append(val)
        return self.__ptpx_power_report_files_

    # Parse the timing reports under a defined taskpattern = re.compile(r'leak\s*power', re.IGNORECASE)
    def __parse_timing_report__(self, task_idx, design_name, rpt_file):
        curr_state = self.__TRPT_PARSE_START_
        with open(rpt_file, encoding="utf-8", mode="r") as frpt:
            line_no = 0
            ptrcnt = 0
            tcnt = 0
            trow = {self.__TDB_DSGN_: design_name}
            for line in frpt.readlines():
                # Remove all the spaces
                line_str = line.strip()
                # Find the start point
                if curr_state == self.__TRPT_PARSE_START_ and line_str.startswith(
                    self.__TRPT_STARTPOINT_
                ):
                    spoint_str = line_str.split(self.__TRPT_STARTPOINT_)[1]
                    trow[self.__TDB_STRTP_] = spoint_str
                    logging.debug(f"{self.__TDB_STRTP_} is {spoint_str}")
                    curr_state = self.__TRPT_PARSE_END_
                    continue
                # Find the end point
                if curr_state == self.__TRPT_PARSE_END_ and line_str.startswith(
                    self.__TRPT_ENDPOINT_
                ):
                    epoint_str = line_str.split(self.__TRPT_ENDPOINT_)[1]
                    trow[self.__TDB_ENDP_] = epoint_str
                    logging.debug(f"{self.__TDB_ENDP_} is {epoint_str}")
                    curr_state = self.__TRPT_PARSE_POINT_STAGE1_
                if curr_state == self.__TRPT_PARSE_POINT_STAGE1_ and line_str.startswith(
                    self.__TRPT_DELIM_
                ):
                    curr_state = self.__TRPT_PARSE_POINT_STAGE2_
                    continue
                if curr_state == self.__TRPT_PARSE_POINT_STAGE2_:
                    if self.__ptpx_timing_report_parser_options_[task_idx][
                        TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH
                    ]:
                        if line_str.startswith(self.__TRPT_TARR_):
                            tarr_str = line_str.split(self.__TRPT_TARR_)[1].strip()
                            trow[self.__TDB_TARR_] = abs(float(tarr_str)) * self.__time_unit_
                            logging.debug(f"{self.__TDB_TARR_} is {tarr_str}")
                    if line_str.startswith(self.__TRPT_DELIM_):
                        curr_state = self.__TRPT_PARSE_TDATA_
                        continue
                # Find all the arrival, required and slack in timing
                if curr_state == self.__TRPT_PARSE_TDATA_:
                    if line_str.startswith(self.__TRPT_TARR_):
                        tarr_str = line_str.split(self.__TRPT_TARR_)[1].strip()
                        trow[self.__TDB_TARR_] = abs(float(tarr_str)) * self.__time_unit_
                        logging.debug(f"{self.__TDB_TARR_} is {tarr_str}")
                        tcnt += 1
                    if line_str.startswith(self.__TRPT_TREQ_):
                        treq_str = line_str.split(self.__TRPT_TREQ_)[1].strip()
                        trow[self.__TDB_TREQ_] = abs(float(treq_str)) * self.__time_unit_
                        logging.debug(f"{self.__TDB_TREQ_} is {treq_str}")
                        tcnt += 1
                    if line_str.startswith(self.__TRPT_TSLK_):
                        tslk_raw_str = line_str.split(self.__TRPT_TSLK_)[1].strip()
                        tslk_str = tslk_raw_str.split(")")[1].strip()
                        sslk_str = tslk_raw_str.split(")")[0].split("(")[1].strip()
                        trow[self.__TDB_TSLK_] = float(tslk_str) * self.__time_unit_
                        trow[self.__TDB_SSLK_] = sslk_str
                        logging.debug(f"{self.__TDB_TSLK_} is {tslk_str}")
                        logging.debug(f"{self.__TDB_SSLK_} is {sslk_str}")
                        tcnt += 1
                    # For an unconstrained path
                    if self.__ptpx_timing_report_parser_options_[task_idx][
                        TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH
                    ] and line_str.startswith(self.__TRPT_UNCONSTDPATH_):
                        curr_state = self.__TRPT_PARSE_START_
                        tcnt = 0
                        # Fill require time, slack and status
                        if self.__TDB_TARR_ not in trow:
                            raise Exception(
                                f"Required syntax '{self.__TDB_TARR_}' is not found in unconstrained paths of report file '{rpt_file}'. Please double check"
                            )
                        trow[self.__TDB_TREQ_] = 0.0
                        trow[self.__TDB_TSLK_] = (
                            0.0 - float(trow[self.__TDB_TARR_]) * self.__time_unit_
                        )
                        trow[self.__TDB_SSLK_] = self.__TDB_UNCONSTDPATH_SSLK_
                        logging.debug(f"Force {self.__TDB_TREQ_} to {trow[self.__TDB_TREQ_]}")
                        logging.debug(f"Force {self.__TDB_TSLK_} to {trow[self.__TDB_TSLK_]}")
                        logging.debug(f"Force {self.__TDB_SSLK_} to {trow[self.__TDB_SSLK_]}")
                        # Add the time info to database
                        self.__ptpx_timing_report_datas_[task_idx].append(trow.copy())
                    elif tcnt == 3:
                        curr_state = self.__TRPT_PARSE_START_
                        tcnt = 0
                        # Add the time info to database
                        self.__ptpx_timing_report_datas_[task_idx].append(trow.copy())

    # Parse the power reports under a defined task
    def __parse_power_report__(self, task_idx, rpt_file):
        info_list = []
        info_list_strip = []
        info_list_strip_join = []
        first_data = []
        with open(rpt_file, encoding="utf-8", mode="r") as frpt:
            lines = frpt.readlines()
            for line in range(len(lines)):
                if flag_sentence in lines[line]:
                    info_list = lines[line:-1]
                    break
                else:
                    pass
            frpt.close()
        for info in info_list:
            info = info.split(" ")
            info = [item.strip() for item in info if item != ""]
            info_list_strip.append(info)
        for infoo in range(len(info_list_strip)):
            if character in info_list_strip[infoo][0]:
                if character * 30 in info_list_strip[infoo][0]:
                    info_list_strip = (
                        info_list_strip[infoo - 2 : infoo] + info_list_strip[infoo + 1 :]
                    )

                    break
        info_list_strip = [
            sublist for sublist in info_list_strip if not any(character in item for item in sublist)
        ]
        info_list_strip_join = info_list_strip[2:]
        result = [
            "".join(pair)
            for pair in zip_longest(info_list_strip[0], info_list_strip[1][1:], fillvalue="")
        ]
        result.insert(0, info_list_strip[1][0])
        info_list_strip_join.insert(0, result)
        info_list_strip_join = info_list_strip_join[:2] + info_list_strip_join[3:]
        for i in range(len(info_list_strip_join)):
            if len(info_list_strip_join[i]) != len(info_list_strip_join[0]):
                # info_list_strip_join[i][0] = info_list_strip_join[i][0]+info_list_strip_join[i][1]
                if info_list_strip_join[0][0] == HIERARCHY_NAME:
                    del info_list_strip_join[i][1]
                if info_list_strip_join[0][0] == CELL_NAME:
                    first_data = info_list_strip_join[0]
                    for j in range(len(first_data)):
                        if first_data[j] == flag_character:
                            first_data[j] = first_data[j] + first_data[j + 1]
                            del first_data[j + 1]
                            break
                        info_list_strip_join[0] = first_data
        self.__ptpx_power_report_datas_ = info_list_strip_join

    # Parse the timing reports under a defined task
    def parse_timing_reports_by_task(self, task_idx):
        self.__ptpx_timing_report_datas_[task_idx] = []
        for rpt_file in self.__ptpx_timing_report_files_[task_idx]:
            # Parse the report file
            self.__parse_timing_report__(
                task_idx, self.__ptpx_timing_report_designs_[task_idx][rpt_file], rpt_file
            )
        self.__analyze_timing_data__(task_idx)

    # Parse the power reports under a defined task
    def parse_power_reports_by_task(self, task_idx):
        self.__ptpx_power_report_datas_[task_idx] = []
        for rpt_file in self.__ptpx_power_report_files_[task_idx]:
            # Parse the report file
            self.__parse_power_report__(task_idx, rpt_file)

        # self.__analyze_timing_data__(task_idx)

    # Calculate the max, min and average for the timing data
    def __analyze_timing_data__(self, task_idx):
        # Initialize stats
        max_attr = {}
        min_attr = {}
        avg_attr = {}
        data_row = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
        avg_cnt = 0
        for trow_data in self.__ptpx_timing_report_datas_[task_idx]:
            # Update stats
            for tag in data_row:
                if tag not in trow_data:
                    raise Exception(
                        f"{tag} not found in the report for timing summary task '{self.__ptpx_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                    )
                if tag not in max_attr:
                    max_attr[tag] = float(trow_data[tag])
                else:
                    max_attr[tag] = max(max_attr[tag], float(trow_data[tag]))
                if tag not in min_attr:
                    min_attr[tag] = float(trow_data[tag])
                else:
                    min_attr[tag] = min(min_attr[tag], float(trow_data[tag]))
                if tag not in avg_attr:
                    avg_attr[tag] = float(trow_data[tag])
                else:
                    avg_attr[tag] += float(trow_data[tag])
            avg_cnt += 1
        for tag in data_row:
            if avg_cnt == 0:
                avg_attr[tag] = 0
            else:
                avg_attr[tag] = avg_attr[tag] / avg_cnt
        # Updata database
        self.__ptpx_timing_report_stats_[task_idx] = {}
        for tag in data_row:
            self.__ptpx_timing_report_stats_[task_idx][tag] = {}
            if tag not in max_attr:
                raise Exception(
                    f"Maximum of {tag} not found in the report for timing summary task '{self.__ptpx_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            if tag not in min_attr:
                raise Exception(
                    f"Minimum of {tag} not found in the report for timing summary task '{self.__ptpx_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            if tag not in avg_attr:
                raise Exception(
                    f"Average of {tag} not found in the report for timing summary task '{self.__ptpx_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            self.__ptpx_timing_report_stats_[task_idx][tag][self.__TDB_MAX_] = max_attr[tag]
            self.__ptpx_timing_report_stats_[task_idx][tag][self.__TDB_MIN_] = min_attr[tag]
            self.__ptpx_timing_report_stats_[task_idx][tag][self.__TDB_AVG_] = avg_attr[tag]

    # Write timing data to a csv
    def write_timing_variable_to_yaml(
        self, task_idx, yaml_file, append2file, yvars, timing_type, data_type, scale_factor
    ):
        # Sanity checks
        if timing_type not in self.__ptpx_timing_report_stats_[task_idx]:
            timing_types = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
            timing_type_str = "[" + "|".join(timing_types) + "]"
            raise Exception(f"Timing type '{timing_type}' is not valid. Expect {timing_type_str}")
        if data_type not in self.__ptpx_timing_report_stats_[task_idx][timing_type]:
            data_types = [self.__TDB_MAX_, self.__TDB_MIN_, self.__TDB_AVG_]
            data_type_str = "[" + "|".join(data_types) + "]"
            raise Exception(f"Timing data type '{data_type}' is not valid. Expect {data_type_str}")
        # Write to file
        file_write_type = "w"
        if append2file:
            file_write_type = "a"
        # Create directories if does not exist
        os.makedirs(os.path.dirname(yaml_file), exist_ok=True)
        with open(yaml_file, file_write_type) as yfile:
            for yvar in yvars:
                yfile.write(
                    f"{yvar}: {scale_factor * self.__ptpx_timing_report_stats_[task_idx][timing_type][data_type]}\n"
                )

    # Write timing data to a csv
    def write_timing_variable_to_csv(self, task_idx, csv_file, append2file, yvars, timing_type):
        # Sanity checks
        if timing_type not in self.__ptpx_timing_report_stats_[task_idx]:
            timing_types = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
            timing_type_str = "[" + "|".join(timing_types) + "]"
            raise Exception(f"Timing type '{timing_type}' is not valid. Expect {timing_type_str}")
        stats_row = [self.__TDB_MAX_, self.__TDB_MIN_, self.__TDB_AVG_]
        # Write to file
        file_write_type = "w"
        if append2file:
            file_write_type = "a"
        # Create directories if does not exist
        os.makedirs(os.path.dirname(csv_file), exist_ok=True)
        with open(csv_file, file_write_type) as csvf:
            spamwriter = csv.writer(csvf, delimiter=",", quotechar="|", quoting=csv.QUOTE_MINIMAL)
            # Add a head row, if not append to any file
            if not append2file:
                head_row = [""]
                head_row.extend(stats_row)
                spamwriter.writerow(head_row)
            for yvar in yvars:
                data_row = []
                data_row.append(yvar)
                for data_type in stats_row:
                    data_row.append(
                        self.__ptpx_timing_report_stats_[task_idx][timing_type][data_type]
                    )
                spamwriter.writerow(data_row)

    # Write power data to a csv
    def write_power_variable_to_csv(self, task_idx, csv_file, csv_type, csv_type_hierachy_level):
        # Create directories if does not exist
        csv_type_keyword = csv_type.split(" ")[0]
        power_report_datas_for_csv = []
        integer_csv = 0
        if self.__ptpx_power_report_datas_:
            os.makedirs(os.path.dirname(csv_file), exist_ok=True)
            for i in range(len(self.__ptpx_power_report_datas_[0])):
                if csv_type_keyword.lower() in str(self.__ptpx_power_report_datas_[0][i].lower()):
                    integer_csv = i
            for element in range(len(self.__ptpx_power_report_datas_)):

                for ele in range(len(self.__ptpx_power_report_datas_[element])):

                    if ele == integer_csv:
                        if csv_type_hierachy_level == 2:

                            if (
                                self.__ptpx_power_report_datas_[element][0]
                                .split(flag_character)[0]
                                .startswith(specify_keyword)
                            ):
                                power_report_datas_for_csv.append(
                                    [
                                        self.__ptpx_power_report_datas_[element][0].split("(")[0],
                                        self.__ptpx_power_report_datas_[element][integer_csv],
                                    ]
                                )

                        elif csv_type_hierachy_level == "all":
                            power_report_datas_for_csv.append(
                                [
                                    self.__ptpx_power_report_datas_[element][0].split("(")[0],
                                    self.__ptpx_power_report_datas_[element][integer_csv],
                                ]
                            )
                        elif csv_type_hierachy_level is None:
                            raise ValueError("You must config csv hierachy_level in yaml file!!!!")
                        else:
                            raise ValueError(
                                "Csv hierachy_level is invalid,you can only enter 2 or 'all'!!!!!"
                            )
                        break
            if csv_type_hierachy_level == 2:
                power_report_datas_for_csv.insert(
                    0,
                    [
                        self.__ptpx_power_report_datas_[0][0],
                        self.__ptpx_power_report_datas_[0][integer_csv],
                    ],
                )
        else:
            raise ValueError("CSV data is empty!! There is no tile data!!!!")
            exit(-1)

        # power_report_datas_for_csv.insert(
        #     0,
        #     [
        #         self.__ptpx_power_report_datas_[0][integer_csv],
        #     ],
        # )

        with open(csv_file, encoding="utf-8", mode="w") as csvf:
            writer = csv.writer(csvf)
            for row in power_report_datas_for_csv:
                writer.writerow(row)
            csvf.close()

    # Write timing data to a csv
    def write_timing_table(self, task_idx, sum_file):
        head_row = [
            self.__TDB_DSGN_,
            self.__TDB_STRTP_,
            self.__TDB_ENDP_,
            self.__TDB_TREQ_,
            self.__TDB_TARR_,
            self.__TDB_TSLK_,
            self.__TDB_SSLK_,
        ]
        data_row = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        with open(sum_file, "w") as sumf:
            spamwriter = csv.writer(sumf, delimiter=",", quotechar="|", quoting=csv.QUOTE_MINIMAL)
            spamwriter.writerow(head_row)
            for trow_data in self.__ptpx_timing_report_datas_[task_idx]:
                curr_row = []
                for tag in head_row:
                    curr_row.append(trow_data[tag])
                # Write a new row
                spamwriter.writerow(curr_row)
            # Write a splitter
            spamwriter.writerow([])
            # Write max, min and average
            stats_row = [self.__TDB_MAX_, self.__TDB_MIN_, self.__TDB_AVG_]
            for stats_tag in stats_row:
                stats_row = []
                stats_row.append("")
                stats_row.append("")
                stats_row.append(stats_tag)
                for data_tag in data_row:
                    stats_row.append(
                        self.__ptpx_timing_report_stats_[task_idx][data_tag][stats_tag]
                    )
                stats_row.append("")
                spamwriter.writerow(stats_row)

    # Write timing data histogram
    def write_timing_histogram(self, task_idx, sum_file, plot_title):
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        # 1. Collect data
        path_delay = []
        for trow_data in self.__ptpx_timing_report_datas_[task_idx]:
            path_delay.append(trow_data[self.__TDB_TARR_])

        # 2. Create a distribution histogram
        # Specify bin edges in your favor
        plt.hist(path_delay, bins="auto", edgecolor="black")
        # Add labels and title
        plt.xlabel("Delay (ns)")
        plt.ylabel("Path Num")
        # todo: make the title configurable through task yamel file
        # plot_title  = plot_title.replace('_', ' ').title + ' Histogram Plot'
        plt.title(plot_title + " Histogram Plot")
        # plt.title('Path Delay Histogram Plot')
        # Show the plot
        # plt.show()
        # Set the figure dimensions
        fig = plt.gcf()
        fig.set_size_inches(4, 2)  # Set the width and height in inches
        plt.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close()

    # Write power data histogram
    def write_power_histogram(
        self, task_idx, sum_file, plot_title, histogram_type, histogram_type_hierachy_level
    ):
        integer_hist = 0
        power_report_datas_for_hist = []
        if self.__ptpx_power_report_datas_:
            histogram_type_keyword = histogram_type.split(" ")[0]

            for i in range(len(self.__ptpx_power_report_datas_[0])):
                if histogram_type_keyword.lower() in str(
                    self.__ptpx_power_report_datas_[0][i].lower()
                ):
                    integer_hist = i
            for element in range(len(self.__ptpx_power_report_datas_)):
                for ele in range(len(self.__ptpx_power_report_datas_[element])):
                    if ele == integer_hist:
                        if histogram_type_hierachy_level == 2:

                            if (
                                self.__ptpx_power_report_datas_[element][0]
                                .split(flag_character)[0]
                                .startswith(specify_keyword)
                            ):
                                power_report_datas_for_hist.append(
                                    [
                                        self.__ptpx_power_report_datas_[element][0],
                                        self.__ptpx_power_report_datas_[element][integer_hist],
                                    ]
                                )
                        else:
                            raise ValueError(
                                "Histogram_type_hierachy_level only supports input value 2!!!!Please confirm that you have entered the correct value."
                            )
                        break
        else:
            raise ValueError("Histogram data is empty!! There is no tile data!!!!")
            exit(-1)
        key_list = []
        value_list = []
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        for element in range(len(power_report_datas_for_hist[1:])):
            value_list.append(float(power_report_datas_for_hist[1:][element][1]))
            key_list.append(power_report_datas_for_hist[1:][element][0])
        # Draw a histogram
        plt.figure(figsize=(12, 6))
        plt.bar(key_list, value_list, color="blue")
        plt.grid(True)
        plt.xticks(rotation=90)
        plt.xlabel("Tiles")
        plt.ylabel("Power Values")
        plt.title("Tile Values Histogram")
        # Set the y-axis ticks.
        plt.gca().yaxis.set_major_locator(
            MaxNLocator(integer=True)
        )  # Ensure that the scale is an integer.
        plt.gca().yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, _: f"{x:.1e}")
        )  # scientific notation format
        plt.tight_layout()
        plt.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close()

    # Write power data distribution
    def write_power_distribution(
        self, task_idx, sum_file, distribution_type, distribution_type_hierachy_level
    ):
        power_report_datas_for_dist = []
        integer_dist = 0
        if self.__ptpx_power_report_datas_:
            distribution_type_keyword = distribution_type.split(" ")[0]
            for i in range(len(self.__ptpx_power_report_datas_[0])):
                if distribution_type_keyword.lower() in str(
                    self.__ptpx_power_report_datas_[0][i].lower()
                ):
                    integer_dist = i
            for element in range(len(self.__ptpx_power_report_datas_)):
                for ele in range(len(self.__ptpx_power_report_datas_[element])):
                    if ele == integer_dist:
                        if distribution_type_hierachy_level == 2:

                            if (
                                self.__ptpx_power_report_datas_[element][0]
                                .split(flag_character)[0]
                                .startswith(specify_keyword)
                            ):
                                power_report_datas_for_dist.append(
                                    [
                                        self.__ptpx_power_report_datas_[element][0].split("(")[0],
                                        self.__ptpx_power_report_datas_[element][integer_dist],
                                    ]
                                )
                        else:
                            # power_report_datas_for_dist = self.__ptpx_power_report_datas_
                            raise ValueError(
                                "Distribution_type_hierachy_level only supports input value 2!!!!Please confirm that you have entered the correct value."
                            )
                        break
        else:
            raise ValueError("Distribution data is empty!! There is no tile data!!!!")
            exit(-1)

        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        ax_matrix = []
        h_coordiante_max = 0
        v_coordiante_max = 0
        for element in range(len(power_report_datas_for_dist)):
            mid_matrix = []
            data = power_report_datas_for_dist[element][0].split(tile_flag)[-1].split(mark_flag)
            data = [ele.replace("_", "") for ele in data]
            data = [int(ele) for ele in data]
            if data[0] > h_coordiante_max:
                h_coordiante_max = data[0]
            if data[1] > v_coordiante_max:
                v_coordiante_max = data[1]
            mid_matrix.append(data)
            mid_matrix.append(float(power_report_datas_for_dist[element][1]))
            ax_matrix.append(mid_matrix)

        # Create a v_coordiante_max by 18 array, initialized to 0.
        heatmap_data = np.zeros((v_coordiante_max + 1, h_coordiante_max + 1))
        vmin = ax_matrix[0][-1]
        vmax = ax_matrix[0][-1]
        # Fill the heatmap data.
        for point in ax_matrix:
            (x, y), value = point
            heatmap_data[y, x] = value

        # Calculate the minimum and maximum values.
        for i in range(len(ax_matrix)):
            if ax_matrix[i][-1] > vmax:
                vmax = ax_matrix[i][-1]
            if ax_matrix[i][-1] < vmin:
                vmin = ax_matrix[i][-1]
        # Create a heatmap.
        plt.imshow(
            heatmap_data, cmap="viridis", aspect="auto", origin="lower", vmin=vmin, vmax=vmax
        )
        # add a colorbar
        cbar = plt.colorbar(label="Value")
        # Set the ticks of the color bar.
        num_ticks = 15  # Set the number of ticks
        cbar.set_ticks(
            np.linspace(vmin, vmax, num_ticks)
        )  # Set ticks between the minimum and maximum values
        cbar.set_ticklabels(
            [f"{tick:.2e}" for tick in np.linspace(vmin, vmax, num_ticks)]
        )  # Display in scientific notation format

        # Set the x and y axis ticks
        plt.xticks(np.arange(h_coordiante_max + 1), labels=np.arange(0, h_coordiante_max + 1))
        plt.yticks(np.arange(v_coordiante_max + 1), labels=np.arange(0, v_coordiante_max + 1))

        # Set the limits of the x and y axes, with the origin at (0, 0)
        plt.xlim(-0.5, h_coordiante_max + 0.5)  # Set the x-axis range to align the grid
        plt.ylim(-0.5, v_coordiante_max + 0.5)  # Set the y-axis range to align the grid

        # Add grid lines at the boundaries of the heatmap blocks
        plt.gca().set_xticks(np.arange(-0.5, h_coordiante_max, 1), minor=True)
        plt.gca().set_yticks(np.arange(-0.5, v_coordiante_max, 1), minor=True)
        plt.gca().grid(which="minor", color="white", linestyle="-", linewidth=1)

        # Set aspect ratio to be equal
        plt.gca().set_aspect("equal", adjustable="box")

        plt.title("Density Grid")
        plt.xlabel("X Coordinate")
        plt.ylabel("Y Coordinate")

        plt.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close()

    # Write timing data bar
    def write_timing_bar(self, task_idx, sum_file, plot_title):
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        # 1. Collect data
        path_delay = []
        for trow_data in self.__ptpx_timing_report_datas_[task_idx]:
            path_delay.append(trow_data[self.__TDB_TARR_])

        # 2. Create a raw bar illustration
        plt.bar(range(len(path_delay)), path_delay, edgecolor="black")
        # Add labels and title
        plt.xlabel("Path ID")
        plt.ylabel("Delay (ns)")
        # todo: make the title configurable through task yamel file
        plt.title(plot_title + " Bar Plot")
        # Show the plot
        # Set the figure dimensions
        fig = plt.gcf()
        fig.set_size_inches(10, 5)  # Set the width and height in inches
        plt.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close()
        # plt.show()

    # Clear all the data
    def clear(self):
        self.__init__()


# target name to find is clb_lr_delay
