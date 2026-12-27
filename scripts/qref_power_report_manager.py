import logging
import os
import csv
import re
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator


# Class of a QREF power report manager
class QrefPowerReportManager:
    # Constants
    CELL_INTERNAL_POWER = "Internal Power"
    CELL_SWITCH_POWER = "Switching Power"
    CELL_LEAKAGE_POWER = "Leakage Power"
    CELL_TOTAL_POWER = "Total Power"
    HIERARCHY_NAME = "Hierarchy"
    flag_character = "("
    PERCENT_NAME = "% Total"
    DEFAULT_AXIS_PATTERN = "tile_[x]__[y]_"

    # One table row: indent, instance name, four power values and the percentage
    NUMBER_PATTERN = r"(?:[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?|[-+]?(?:nan|inf))"
    ROW_PATTERN = re.compile(
        r"^(?P<indent>\s*)(?P<instance>\S.*?)"
        + rf"\s+(?P<internal>{NUMBER_PATTERN})"
        + rf"\s+(?P<switching>{NUMBER_PATTERN})"
        + rf"\s+(?P<leakage>{NUMBER_PATTERN})"
        + rf"\s+(?P<total>{NUMBER_PATTERN})"
        + rf"\s+(?P<pct>{NUMBER_PATTERN})\s*$"
    )
    UNIT_PATTERN = re.compile(r"^Power Unit\s*:\s*(\S+)", re.IGNORECASE)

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

    # Parse one power report and add its entities to the task database
    #
    # self.__qref_power_report_datas_[task_idx] is a list of entities in report order:
    #   {
    #     "name": instance name,       "path": names from the root, joined by "/"
    #     "level": 1 for a root,       "parent": index of the parent entity, or None
    #     "children": [indices of the direct child entities]
    #     "Internal Power", "Switching Power", "Leakage Power", "Total Power", "% Total": float
    #     "unit": power unit,          "report": source file
    #   }
    def __parse_power_report__(self, task_idx, rpt_file):
        entities = self.__qref_power_report_datas_[task_idx]
        first_idx = len(entities)
        unit = None
        in_table = False
        has_rows = False
        ancestors = []  # (indent width, entity index), from the root down

        with open(rpt_file, encoding="utf-8", mode="r") as frpt:
            for line_no, raw_line in enumerate(frpt, start=1):
                line = raw_line.rstrip().expandtabs()
                stripped = line.strip()

                if not in_table:
                    unit_match = self.UNIT_PATTERN.match(stripped)
                    if unit_match:
                        unit = unit_match.group(1)
                    if self.__is_table_header__(stripped):
                        in_table = True
                        has_rows = False
                        ancestors = []
                    continue

                if not stripped:
                    continue
                if set(stripped) == {"-"}:
                    # The line under the header opens the table, the next one closes it
                    if has_rows:
                        in_table = False
                    continue

                match = self.ROW_PATTERN.match(line)
                if not match:
                    logging.warning(f"Skipped line {line_no} of '{rpt_file}': {stripped!r}")
                    continue

                # The parent is the closest row above with a smaller indent
                indent = len(match.group("indent"))
                sibling_indent = None
                while ancestors and ancestors[-1][0] >= indent:
                    sibling_indent = ancestors.pop()[0]
                if ancestors and sibling_indent is not None and sibling_indent != indent:
                    raise ValueError(
                        f"Inconsistent indent at line {line_no} of '{rpt_file}': {stripped!r}"
                    )

                name = match.group("instance")
                idx = len(entities)
                parent = ancestors[-1][1] if ancestors else None
                path = name
                if parent is not None:
                    path = entities[parent]["path"] + "/" + name
                    entities[parent]["children"].append(idx)

                entities.append(
                    {
                        "name": name,
                        "path": path,
                        "level": len(ancestors) + 1,
                        "parent": parent,
                        "children": [],
                        self.CELL_INTERNAL_POWER: float(match.group("internal")),
                        self.CELL_SWITCH_POWER: float(match.group("switching")),
                        self.CELL_LEAKAGE_POWER: float(match.group("leakage")),
                        self.CELL_TOTAL_POWER: float(match.group("total")),
                        self.PERCENT_NAME: float(match.group("pct")),
                        "unit": unit,
                        "report": rpt_file,
                    }
                )
                ancestors.append((indent, idx))
                has_rows = True

        if len(entities) == first_idx:
            logging.warning(f"No power table rows parsed from '{rpt_file}'.")

    def __is_table_header__(self, stripped):
        lower = stripped.lower()
        if lower.startswith("instance"):
            return True
        return (
            lower.startswith(("hierarchy", "cell"))
            and not lower.startswith("hierarchy depth")
            and any(key in lower for key in ("internal", "leakage", "total", "power"))
        )

    # Map a requested type, e.g. "Int Power", to a column name and its short title
    def __find_column__(self, power_type):
        keyword = power_type.split(" ")[0].lower()
        columns = {
            "internal": (self.CELL_INTERNAL_POWER, "Internal"),
            "switching": (self.CELL_SWITCH_POWER, "Switching"),
            "leakage": (self.CELL_LEAKAGE_POWER, "Leakage"),
            "total": (self.CELL_TOTAL_POWER, "Total"),
        }
        for prefix, column in columns.items():
            if keyword.startswith(prefix):
                return column
        raise ValueError(f"Unknown power type '{power_type}'")

    # (name, entity) pairs of a task at one hierarchy level whose name matches the pattern.
    # In the pattern, "*" matches any text and "?" any single character; all other
    # characters, including "[" and "]", are literal.
    def __select_by_pattern__(self, task_idx, level, pattern):
        datas = self.__qref_power_report_datas_
        entities = datas[task_idx] if task_idx < len(datas) else []
        if not entities:
            raise ValueError("Power data is empty!! Please parse the power reports first")

        regex = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
        selected = []
        for entity in entities:
            name = entity["name"].split(self.flag_character)[0]
            if entity["level"] == level and re.fullmatch(regex, name):
                selected.append((name, entity))
        return selected

    # Parse the power reports under a defined task
    def parse_power_reports_by_task(self, task_idx):
        self.__qref_power_report_datas_[task_idx] = []
        for rpt_file in self.__qref_power_report_files_[task_idx]:
            # Parse the report file
            logging.info(f"Analyzing power report:\n\t{rpt_file}")
            self.__parse_power_report__(task_idx, rpt_file)
            logging.info(f"Done")

    # Write the entries at one hierarchy level whose name matches the pattern.
    def write_power_variable_to_csv(
        self, task_idx, csv_file, csv_type, csv_type_hierachy_level, csv_data_matching_pattern="*"
    ):
        column, title = self.__find_column__(csv_type)
        selected = self.__select_by_pattern__(
            task_idx, csv_type_hierachy_level, csv_data_matching_pattern
        )
        rows = [[name, entity[column]] for name, entity in selected]

        if not rows:
            logging.warning(
                f"No entries at level {csv_type_hierachy_level} match "
                f"{csv_data_matching_pattern!r}; skipping '{csv_file}'."
            )
            return

        os.makedirs(os.path.dirname(csv_file), exist_ok=True)
        logging.info(f"Generating power summary table:\n\t{csv_file}")
        with open(csv_file, encoding="utf-8", mode="w", newline="") as csvf:
            writer = csv.writer(csvf)
            writer.writerow([self.HIERARCHY_NAME, title])
            writer.writerows(rows)
        logging.info(f"Done")

    def write_power_histogram(
        self,
        task_idx,
        sum_file,
        plot_title,
        histogram_type,
        histogram_type_hierachy_level,
        histogram_data_matching_pattern="*",
    ):
        column, _ = self.__find_column__(histogram_type)
        selected = self.__select_by_pattern__(
            task_idx, histogram_type_hierachy_level, histogram_data_matching_pattern
        )
        if not selected:
            logging.warning(
                f"No entries at level {histogram_type_hierachy_level} match "
                f"{histogram_data_matching_pattern!r}; skipping '{sum_file}'."
            )
            return

        units = {entity["unit"] for _, entity in selected}
        if len(units) > 1:
            raise ValueError(f"Cannot mix power units in one histogram: {units}")
        unit = units.pop()

        logging.info(f"Generating power summary histogram:\n\t{sum_file}")
        directory = os.path.dirname(sum_file)
        if directory:
            os.makedirs(directory, exist_ok=True)
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.hist([entity[column] for _, entity in selected], bins="auto", edgecolor="black")
        ax.set_xlabel(f"{histogram_type} ({unit})" if unit else histogram_type)
        ax.set_ylabel("Instance Num")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_title(f"{plot_title} Histogram Plot")
        fig.savefig(sum_file, dpi=300, bbox_inches="tight", pad_inches=0.1)
        plt.close(fig)
        logging.info(f"Done")

    # Turn an axis pattern such as "tile_[x]__[y]_" into a regular expression.
    # [x] and [y] each stand for a non-negative integer; all other text is literal.
    def __compile_axis_pattern__(self, axis_pattern):
        if axis_pattern.count("[x]") != 1 or axis_pattern.count("[y]") != 1:
            raise ValueError(
                f"Axis pattern {axis_pattern!r} must contain [x] and [y] exactly once each"
            )
        regex = re.escape(axis_pattern)
        for axis in ("x", "y"):
            regex = regex.replace(re.escape(f"[{axis}]"), rf"(?P<{axis}>\d+)")
        return re.compile(regex)

    def write_power_distribution(
        self,
        task_idx,
        sum_file,
        distribution_type,
        distribution_type_hierachy_level,
        axis_pattern=DEFAULT_AXIS_PATTERN,
    ):
        column, _ = self.__find_column__(distribution_type)
        pattern = self.__compile_axis_pattern__(axis_pattern)
        datas = self.__qref_power_report_datas_
        entities = datas[task_idx] if task_idx < len(datas) else []
        if not entities:
            raise ValueError("Distribution data is empty!! Please parse the power reports first")

        logging.info(f"Generating power summary 2D plot:\n\t{sum_file}")
        os.makedirs(os.path.dirname(sum_file), exist_ok=True)
        points = {}  # (x, y) -> power value
        for entity in entities:
            if entity["level"] != distribution_type_hierachy_level:
                continue
            match = pattern.fullmatch(entity["name"].split(self.flag_character)[0])
            if not match:
                continue
            coords = (int(match.group("x")), int(match.group("y")))
            if coords in points:
                logging.warning(f"More than one entry at {coords}; using '{entity['path']}'.")
            points[coords] = entity[column]

        if not points:
            logging.warning(
                f"No entries at level {distribution_type_hierachy_level} match "
                f"{axis_pattern!r}; skipping '{sum_file}'."
            )
            return

        h_coordiante_max = max(x for x, _ in points)
        v_coordiante_max = max(y for _, y in points)

        heatmap_data = np.zeros((v_coordiante_max + 1, h_coordiante_max + 1))
        for (x, y), value in points.items():
            heatmap_data[y, x] = value

        vmin = min(points.values())
        vmax = max(points.values())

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
        logging.info(f"Done")

    # Clear all the data
    def clear(self):
        self.__init__()
