import logging
import os
import csv
import matplotlib.pyplot as plt

# Constants
TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH = "allow_unconstrained_path"


# Class of a QREF timing report manager
class QrefTimingReportManager:
    def __init__(self):
        # Internal data
        self.__qref_timing_report_names_ = []
        self.__qref_timing_report_designs_ = []
        self.__qref_timing_report_files_ = []
        self.__qref_timing_report_datas_ = []
        self.__qref_timing_report_stats_ = []
        self.__qref_timing_report_parser_options_ = []

        self.__error_count_ = 0  # Flag it QREF run is successfully or not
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
        return len(self.__qref_timing_report_names_)

    def create_timing_report_task(self, val):
        idx = len(self.__qref_timing_report_names_)
        self.__qref_timing_report_names_.append(val)
        self.__qref_timing_report_files_.append([])
        self.__qref_timing_report_designs_.append({})
        self.__qref_timing_report_datas_.append([])
        self.__qref_timing_report_stats_.append([])
        self.__qref_timing_report_parser_options_.append({})
        return idx

    def add_timing_report_file_to_task(self, task_idx, design_name, val):
        self.__qref_timing_report_files_[task_idx].append(val)
        self.__qref_timing_report_designs_[task_idx][val] = design_name

    def set_timing_report_allow_unconstrained_path(self, task_idx, val):
        self.__qref_timing_report_parser_options_[task_idx][
            TREPORT_PARSER_OPTION_ALLOW_UNCONSTRAINED_PATH
        ] = val

    # Parse the timing reports under a defined taskpattern = re.compile(r'leak\s*power', re.IGNORECASE)
    def __parse_timing_report__(self, task_idx, design_name, rpt_file):
        curr_state = self.__TRPT_PARSE_START_
        logging.info(f"Analyzing raw timing report: {rpt_file}")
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
                    if self.__qref_timing_report_parser_options_[task_idx][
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
                    if self.__qref_timing_report_parser_options_[task_idx][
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
                        self.__qref_timing_report_datas_[task_idx].append(trow.copy())
                    elif tcnt == 3:
                        curr_state = self.__TRPT_PARSE_START_
                        tcnt = 0
                        # Add the time info to database
                        self.__qref_timing_report_datas_[task_idx].append(trow.copy())

    # Parse the timing reports under a defined task
    def parse_timing_reports_by_task(self, task_idx):
        self.__qref_timing_report_datas_[task_idx] = []
        for rpt_file in self.__qref_timing_report_files_[task_idx]:
            # Parse the report file
            self.__parse_timing_report__(
                task_idx, self.__qref_timing_report_designs_[task_idx][rpt_file], rpt_file
            )
        logging.info(f"Analyzing timing data")
        self.__analyze_timing_data__(task_idx)

    # Calculate the max, min and average for the timing data
    def __analyze_timing_data__(self, task_idx):
        # Initialize stats
        max_attr = {}
        min_attr = {}
        avg_attr = {}
        data_row = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
        avg_cnt = 0
        for trow_data in self.__qref_timing_report_datas_[task_idx]:
            # Update stats
            for tag in data_row:
                if tag not in trow_data:
                    raise Exception(
                        f"{tag} not found in the report for timing summary task '{self.__qref_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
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
        self.__qref_timing_report_stats_[task_idx] = {}
        for tag in data_row:
            self.__qref_timing_report_stats_[task_idx][tag] = {}
            if tag not in max_attr:
                raise Exception(
                    f"Maximum of {tag} not found in the report for timing summary task '{self.__qref_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            if tag not in min_attr:
                raise Exception(
                    f"Minimum of {tag} not found in the report for timing summary task '{self.__qref_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            if tag not in avg_attr:
                raise Exception(
                    f"Average of {tag} not found in the report for timing summary task '{self.__qref_timing_report_names_[task_idx]}'! Please double check the raw report!\n"
                )
            self.__qref_timing_report_stats_[task_idx][tag][self.__TDB_MAX_] = max_attr[tag]
            self.__qref_timing_report_stats_[task_idx][tag][self.__TDB_MIN_] = min_attr[tag]
            self.__qref_timing_report_stats_[task_idx][tag][self.__TDB_AVG_] = avg_attr[tag]

    # Write timing data to a csv
    def write_timing_variable_to_yaml(
        self, task_idx, yaml_file, append2file, yvars, timing_type, data_type, scale_factor
    ):
        # Sanity checks
        if timing_type not in self.__qref_timing_report_stats_[task_idx]:
            timing_types = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
            timing_type_str = "[" + "|".join(timing_types) + "]"
            raise Exception(f"Timing type '{timing_type}' is not valid. Expect {timing_type_str}")
        if data_type not in self.__qref_timing_report_stats_[task_idx][timing_type]:
            data_types = [self.__TDB_MAX_, self.__TDB_MIN_, self.__TDB_AVG_]
            data_type_str = "[" + "|".join(data_types) + "]"
            raise Exception(f"Timing data type '{data_type}' is not valid. Expect {data_type_str}")
        # Write to file
        file_write_type = "w"
        if append2file:
            file_write_type = "a"
        # Create directories if does not exist
        if not append2file:
            logging.info(f"Generating timing summary table (after scaling):\n\t{yaml_file}")
        os.makedirs(os.path.dirname(yaml_file), exist_ok=True)
        with open(yaml_file, file_write_type) as yfile:
            for yvar in yvars:
                yfile.write(
                    f"{yvar}: {scale_factor * self.__qref_timing_report_stats_[task_idx][timing_type][data_type]}\n"
                )

    # Write timing data to a csv
    def write_timing_variable_to_csv(self, task_idx, csv_file, append2file, yvars, timing_type):
        # Sanity checks
        if timing_type not in self.__qref_timing_report_stats_[task_idx]:
            timing_types = [self.__TDB_TREQ_, self.__TDB_TARR_, self.__TDB_TSLK_]
            timing_type_str = "[" + "|".join(timing_types) + "]"
            raise Exception(f"Timing type '{timing_type}' is not valid. Expect {timing_type_str}")
        stats_row = [self.__TDB_MAX_, self.__TDB_MIN_, self.__TDB_AVG_]
        # Write to file
        file_write_type = "w"
        if append2file:
            file_write_type = "a"
        # Create directories if does not exist
        if not append2file:
            logging.info(f"Generating timing summary table (no scaling):\n\t{csv_file}")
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
                        self.__qref_timing_report_stats_[task_idx][timing_type][data_type]
                    )
                spamwriter.writerow(data_row)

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
        logging.info(f"Generating timing summary table:\n\t{sum_file}")
        with open(sum_file, "w") as sumf:
            spamwriter = csv.writer(sumf, delimiter=",", quotechar="|", quoting=csv.QUOTE_MINIMAL)
            spamwriter.writerow(head_row)
            for trow_data in self.__qref_timing_report_datas_[task_idx]:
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
                        self.__qref_timing_report_stats_[task_idx][data_tag][stats_tag]
                    )
                stats_row.append("")
                spamwriter.writerow(stats_row)

    # Write timing data histogram
    def write_timing_histogram(self, task_idx, sum_file, plot_title):
        logging.info(f"Generating timing summary histogram:\n\t{sum_file}")
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        # 1. Collect data
        path_delay = []
        for trow_data in self.__qref_timing_report_datas_[task_idx]:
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

    # Write timing data bar
    def write_timing_bar(self, task_idx, sum_file, plot_title):
        logging.info(f"Generating timing summary barchart:\n\t{sum_file}")
        # Create directories if does not exist
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        # 1. Collect data
        path_delay = []
        for trow_data in self.__qref_timing_report_datas_[task_idx]:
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
