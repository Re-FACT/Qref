import logging
import os
import csv
import re
import matplotlib.pyplot as plt
import numpy as np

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



# Class of a QREF power report manager
class QrefPowerReportManager:
    def __init__(self):
        # Internal data
        self.__qref_power_report_names_ = []
        self.__qref_power_report_files_ = []
        self.__qref_power_report_datas_ = []
        self.__qref_power_report_stats_ = []

    def create_power_report_task(self, val):
        idx = len(self.__qref_power_report_names_)
        self.__qref_power_report_names_.append(val)
        self.__qref_power_report_files_.append([])
        self.__qref_power_report_datas_.append([])
        self.__qref_power_report_stats_.append([])
        return idx

    def add_power_report_file_to_task(self, task_idx, val):
        self.__qref_power_report_files_[task_idx].append(val)
        return self.__qref_power_report_files_

    def __parse_power_report__(self, task_idx, rpt_file):
        rows = []
        header = None
        in_table = False

        row_pattern = re.compile(
            r"^\s*(?P<instance>\S+)\s+"
            r"(?P<internal>[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+"
            r"(?P<switching>[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+"
            r"(?P<leakage>[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+"
            r"(?P<total>[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s+"
            r"(?P<pct>[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)\s*$"
        )

        with open(rpt_file, encoding="utf-8", mode="r") as frpt:
            for raw_line in frpt:
                line = raw_line.rstrip("\r\n")
                stripped = line.strip()

                lower_stripped = stripped.lower()
                is_header = (
                    lower_stripped.startswith("instance")
                    or (
                        lower_stripped.startswith(("hierarchy", "cell"))
                        and not lower_stripped.startswith("hierarchy depth")
                        and ("internal" in lower_stripped or "leakage" in lower_stripped or "total" in lower_stripped or "power" in lower_stripped)
                    )
                )
                if not in_table and is_header:
                    if "% Total" in stripped:
                        prefix, suffix = stripped.split("% Total", 1)
                        tokens = prefix.split() + (
                            ["% Total"] if not suffix.strip() else ["% Total", suffix.strip()]
                        )
                    else:
                        tokens = stripped.split()
                    header = [HIERARCHY_NAME if i == 0 else tok for i, tok in enumerate(tokens)]
                    in_table = True
                    continue

                if in_table:
                    match = row_pattern.match(line)
                    if match:
                        rows.append([
                            match.group("instance").strip(),
                            match.group("internal"),
                            match.group("switching"),
                            match.group("leakage"),
                            match.group("total"),
                            match.group("pct"),
                        ])

        if not rows:
            logging.warning(f"No power table rows parsed from '{rpt_file}'.")
            return

        if header is None:
            header = [
                HIERARCHY_NAME,
                CELL_INTERNAL_POWER,
                CELL_SWITCH_POWER,
                CELL_LEAKAGE_POWER,
                CELL_TOTAL_POWER,
                "% Total",
            ]

        existing = self.__qref_power_report_datas_[task_idx]
        if not existing:
            self.__qref_power_report_datas_[task_idx] = [header] + rows
        else:
            self.__qref_power_report_datas_[task_idx].extend(rows)

    # Parse the power reports under a defined task
    def parse_power_reports_by_task(self, task_idx):
        self.__qref_power_report_datas_[task_idx] = []
        for rpt_file in self.__qref_power_report_files_[task_idx]:
            # Parse the report file
            self.__parse_power_report__(task_idx, rpt_file)

        # self.__analyze_timing_data__(task_idx)

    def write_power_variable_to_csv(self, task_idx, csv_file, csv_type, csv_type_hierachy_level):
        csv_type_keyword = csv_type.split(" ")[0]
        power_report_datas_for_csv = []
        integer_csv = 0
        task_power_data = (
            self.__qref_power_report_datas_[task_idx]
            if task_idx < len(self.__qref_power_report_datas_)
            else []
        )
        if task_power_data:
            os.makedirs(os.path.dirname(csv_file), exist_ok=True)
            header = task_power_data[0]
            for i, col_name in enumerate(header):
                if csv_type_keyword.lower() in str(col_name).lower():
                    integer_csv = i
                    break

            for row in task_power_data[1:]:
                if len(row) > integer_dist:
                    if distribution_type_hierachy_level == 2:
                        inst_name = str(row[0]).strip()
                        if inst_name.split(flag_character)[0].startswith(specify_keyword):
                            power_report_datas_for_dist.append(
                                [inst_name.split("(")[0], row[integer_dist]]
                            )
                    else:
                        raise ValueError(
                            "Distribution_type_hierachy_level only supports input value 2!!!!Please confirm that you have entered the correct value."
                        )

            if csv_type_hierachy_level == 2:
                power_report_datas_for_csv.insert(0, [header[0], header[integer_csv]])
        else:
            raise ValueError("CSV data is empty!! There is no tile data!!!!")

        with open(csv_file, encoding="utf-8", mode="w") as csvf:
            writer = csv.writer(csvf)
            writer.writerows(power_report_datas_for_csv)

    def write_power_histogram(
        self, task_idx, sum_file, plot_title, histogram_type, histogram_type_hierachy_level
    ):
        integer_hist = 0
        power_report_datas_for_hist = []
        task_power_data = (
            self.__qref_power_report_datas_[task_idx]
            if task_idx < len(self.__qref_power_report_datas_)
            else []
        )
        if task_power_data:
            histogram_type_keyword = histogram_type.split(" ")[0]
            header = task_power_data[0]

            for i, col_name in enumerate(header):
                if histogram_type_keyword.lower() in str(col_name).lower():
                    integer_hist = i
                    break

            for row in task_power_data[1:]:
                if len(row) > integer_hist:
                    if histogram_type_hierachy_level == 2:
                        if row[0].split(flag_character)[0].startswith(specify_keyword):
                            power_report_datas_for_hist.append([row[0], row[integer_hist]])
                    else:
                        raise ValueError(
                            "Histogram_type_hierachy_level only supports input value 2!!!!Please confirm that you have entered the correct value."
                        )
        else:
            raise ValueError("Histogram data is empty!! There is no tile data!!!!")

    def write_power_distribution(
        self, task_idx, sum_file, distribution_type, distribution_type_hierachy_level
    ):
        power_report_datas_for_dist = []
        integer_dist = 0
        task_power_data = (
            self.__qref_power_report_datas_[task_idx]
            if task_idx < len(self.__qref_power_report_datas_)
            else []
        )
        if task_power_data:
            distribution_type_keyword = distribution_type.split(" ")[0].lower()
            alias_map = {
                "leak": "leak",
                "int": "internal",
                "switch": "switch",
                "total": "total",
            }
            target_token = alias_map.get(distribution_type_keyword, distribution_type_keyword)

            header = task_power_data[0]
            integer_dist = next(
                (i for i, col_name in enumerate(header) if target_token in str(col_name).lower()),
                None,
            )
            if integer_dist is None:
                raise ValueError(
                    f"Could not find column matching '{distribution_type}' in power report header: {header}"
                )
        else:
            raise ValueError("Distribution data is empty!! There is no tile data!!!!")

        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        ax_matrix = []
        h_coordiante_max = 0
        v_coordiante_max = 0
        for row_name, raw_val in power_report_datas_for_dist:
            coords = row_name.split(tile_flag)[-1].split(mark_flag)
            coords = [int(ele.replace("_", "")) for ele in coords]
            h_coordiante_max = max(h_coordiante_max, coords[0])
            v_coordiante_max = max(v_coordiante_max, coords[1])
            try:
                val = float(raw_val)
            except ValueError as exc:
                raise ValueError(
                    f"Non-numeric value {raw_val!r} for tile {row_name!r} at col {integer_dist} "
                    f"({header[integer_dist]!r})"
                ) from exc
            ax_matrix.append([coords, val])

        heatmap_data = np.zeros((v_coordiante_max + 1, h_coordiante_max + 1))
        for (x, y), value in ax_matrix:
            heatmap_data[y, x] = value

        if not ax_matrix:
            sample = [r[0] for r in task_power_data[1:6] if r]
            logging.warning(
                f"No tile entries matched for power distribution (task_idx={task_idx}, "
                f"hierarchy_level={distribution_type_hierachy_level}, "
                f"parsed_rows={len(task_power_data) - 1}, sample={sample}); skipping '{sum_file}'."
            )
            return

        vmin = min(val for _, val in ax_matrix)
        vmax = max(val for _, val in ax_matrix)

        plt.imshow(
            heatmap_data, cmap="viridis", aspect="auto", origin="lower", vmin=vmin, vmax=vmax
        )
        cbar = plt.colorbar(label="Value")
        num_ticks = 15
        ticks = np.linspace(vmin, vmax, num_ticks)
        cbar.set_ticks(ticks)
        cbar.set_ticklabels([f"{tick:.2e}" for tick in ticks])

        plt.xticks(np.arange(h_coordiante_max + 1), labels=np.arange(0, h_coordiante_max + 1))
        plt.yticks(np.arange(v_coordiante_max + 1), labels=np.arange(0, v_coordiante_max + 1))

        plt.xlim(-0.5, h_coordiante_max + 0.5)
        plt.ylim(-0.5, v_coordiante_max + 0.5)

        plt.gca().set_xticks(np.arange(-0.5, h_coordiante_max, 1), minor=True)
        plt.gca().set_yticks(np.arange(-0.5, v_coordiante_max, 1), minor=True)
        plt.gca().grid(which="minor", color="white", linestyle="-", linewidth=1)
        plt.gca().set_aspect("equal", adjustable="box")

        plt.title("Density Grid")
        plt.xlabel("X Coordinate")
        plt.ylabel("Y Coordinate")

        plt.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close()

    # Clear all the data
    def clear(self):
        self.__init__()
