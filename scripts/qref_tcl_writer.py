import os
import re
import textwrap

# Constants
CMD_SEARCH_PATH = "search_path"
CMD_LINK_PATH = "link_path"
REPORT_TYPE_TIMING = "timing"
REPORT_TYPE_BENCHMARK_TIMING = "benchmark_timing"
REPORT_TYPE_POWER = "power"
FROM_PIN_GROUP = "${from_pin_group}"
TO_PIN_GROUP = "${to_pin_group}"
THROUGH_PIN_GROUP_VAR = "through_pin_group"
DETAILED_REPORT_VAR = " -net -input_pins -significant_digits 6 -nosplit -capacitance -transition_time -include_hierarchical_pins"
PATH_SPEC_RISE = "rise"
PATH_SPEC_FALL = "fall"
PATH_SPEC_DEFAULT = "both"
PATH_SPEC_MAP = {PATH_SPEC_RISE: "rise_", PATH_SPEC_FALL: "fall_", PATH_SPEC_DEFAULT: ""}

# Module-level constants (place next to FROM_PIN_GROUP, PATH_SPEC_MAP, etc.)

# OpenSTA counterpart of the PrimeTime detailed report options
OPENSTA_DETAILED_REPORT_OPTS = " -fields {net input_pin capacitance slew} -digits 6 -no_line_splits"

# PrimeTime-style columns: Point, Fanout, Cap, Trans, Incr, Path
# The Point width must exceed the longest name, or that line's columns shift
OPENSTA_PTPX_STYLE = """sta::set_report_path_field_order {description fanout capacitance slew incr total edge}
sta::set_report_path_field_properties description Point 600 1
sta::set_report_path_field_properties capacitance Cap 10 0
sta::set_report_path_field_properties slew Trans 10 0
sta::set_report_path_field_properties incr Incr 10 0
sta::set_report_path_field_properties total Path 10 0
"""

# Tcl helper: map a hierarchical pin to the leaf pins connected to it inside its instance
OPENSTA_LEAF_PINS_PROC = r"""proc inner_leaf_pins { pins } {
  set result {}
  foreach pin $pins {
    if { ![$pin is_hierarchical] } {
      lappend result $pin
      continue
    }
    set role [expr {[get_property $pin direction] eq "output" ? "driver" : "load"}]
    set prefix "[get_full_name [$pin instance]]/"
    set iter [$pin connected_pin_iterator]
    while { [$iter has_next] } {
      set other [$iter next]
      if { ![$other is_hierarchical] && [$other is_$role]
           && [string first $prefix [get_full_name $other]] == 0 } {
        lappend result $other
      }
    }
    $iter finish
  }
  return $result
}
"""

# Tcl helper: get_pins that tolerates extra hierarchy levels
OPENSTA_DEEP_PINS_PROC = r"""# Like get_pins, but tolerates extra hierarchy levels in front of a named level
# (e.g. *fle*). The outermost matching instance is used, and the pin must belong
# directly to the instance matched by the last level. A bare * is exactly one level
proc deep_pins { pattern } {
  set levels [split $pattern "/"]
  set re_levels {}
  foreach level $levels {
    regsub -all {[][\\^$.|+(){}]} $level {\\&} level_re
    lappend re_levels [string map [list * {[^/]*} ? {[^/]}] $level_re]
  }
  set re "^[lindex $re_levels 0]"
  foreach level [lrange $levels 1 end-1] level_re [lrange $re_levels 1 end-1] {
    if { $level ne "*" } {
      append re "/(?:(?!${level_re}/)\[^/\]+/)*" $level_re
    } else {
      append re "/" $level_re
    }
  }
  append re "/[lindex $re_levels end]\$"

  set result {}
  foreach pin [get_pins -quiet -hierarchical "*/[lindex $levels end]"] {
    if { [regexp -- $re [get_full_name $pin]] } {
      lappend result $pin
    }
  }
  if { [llength $result] == 0 } {
    puts "Error: no pins match '$pattern'"
  } else {
    puts "deep_pins '$pattern': [llength $result] pins, e.g. [get_full_name [lindex $result 0]]"
  }
  return $result
}
"""

# Tcl helper: PTPX-style hierarchical power report.
OPENSTA_HIER_POWER_PROC = r"""proc report_hier_power_visit {parent depth children rows total scale digits width sort_by hide_zero} {
  set names [dict get $children $parent]
  if {$sort_by eq "total"} {
    set ranked {}
    foreach name $names { lappend ranked [list [lindex [dict get $rows $name] 3] $name] }
    set names {}
    foreach item [lsort -real -decreasing -index 0 $ranked] { lappend names [lindex $item 1] }
  }
  foreach name $names {
    set vals [dict get $rows $name]
    set label [lindex [split $name $::hierarchy_separator] end]
    set label "[string repeat {  } $depth]$label"
    set nonzero 0
    foreach v $vals { if {$v != 0.0} { set nonzero 1 } }
    if {!$hide_zero || $nonzero} {
      set pct 0.0
      if {$total != 0.0} { set pct [expr {100.0 * [lindex $vals 3] / $total}] }
      set line [format "%-${width}s" $label]
      foreach v $vals { append line [format "%16.*f" $digits [expr {$v * $scale}]] }
      append line [format "%10.2f" $pct]
      puts $line
    }
    if {[dict exists $children $name]} {
      report_hier_power_visit $name [expr {$depth+1}] $children $rows $total $scale $digits $width $sort_by $hide_zero
    }
  }
}

proc report_hier_power {args} {
  global hierarchy_separator
  set levels 2
  set digits 6
  set unit mW
  set sort_by none
  set hide_zero 0
  for {set i 0} {$i < [llength $args]} {incr i} {
    set opt [lindex $args $i]
    if {$opt eq "-exclude_zero"} { set hide_zero 1; continue }
    if {$opt ni {-hierarchy -digits -unit -sort}} { error "report_hier_power: unknown option $opt" }
    incr i
    if {$i >= [llength $args]} { error "report_hier_power: missing value for $opt" }
    set val [lindex $args $i]
    switch -- $opt {
      -hierarchy {
        if {![string is integer -strict $val] || $val < 1} { error "-hierarchy requires a positive integer" }
        set levels $val
      }
      -digits {
        if {![string is integer -strict $val] || $val < 0} { error "-digits requires a nonnegative integer" }
        set digits $val
      }
      -unit {
        if {$val ni {W mW uW nW}} { error "-unit must be W, mW, uW or nW" }
        set unit $val
      }
      -sort {
        if {$val ni {none total}} { error "-sort must be none or total" }
        set sort_by $val
      }
    }
  }
  set scale [dict get {W 1.0 mW 1000.0 uW 1000000.0 nW 1000000000.0} $unit]
  set blocks {}
  foreach inst [get_cells -quiet -hierarchical *] {
    if {[$inst is_leaf]} { continue }
    set name [get_full_name $inst]
    if {[llength [split $name $hierarchy_separator]] <= $levels} { lappend blocks $inst }
  }
  if {[llength $blocks] == 0} { puts "No hierarchical instances found"; return }
  # Use OpenSTA's native report and parse its four watt-valued columns.
  # Extra precision avoids losing small values before unit conversion.
  set tmp [file tempfile path]
  close $tmp
  set rc [catch {
    report_power -instances $blocks -digits [expr {max(12, $digits+9)}] > $path
    set f [open $path r]
    set data [read $f]
    close $f
  } msg opts]
  file delete -force $path
  if {$rc} { return -options $opts $msg }
  set rows {}
  foreach line [split $data \n] {
    if {[llength $line] < 5} { continue }
    set vals [lrange $line 0 3]
    set valid 1
    foreach v $vals { if {![string is double -strict $v]} { set valid 0; break } }
    if {!$valid} { continue }
    set name [join [lrange $line 4 end] { }]
    dict set rows $name $vals
  }
  if {[dict size $rows] == 0} { error "report_hier_power: no power rows parsed" }
  set children [dict create {} {}]
  set total 0.0
  set width 24
  dict for {name vals} $rows {
    set parts [split $name $hierarchy_separator]
    set parent {}
    for {set j [expr {[llength $parts]-1}]} {$j > 0} {incr j -1} {
      set candidate [join [lrange $parts 0 [expr {$j-1}]] $hierarchy_separator]
      if {[dict exists $rows $candidate]} { set parent $candidate; break }
    }
    dict lappend children $parent $name
    if {$parent eq ""} { set total [expr {$total + [lindex $vals 3]}] }
    set label [lindex $parts end]
    set width [expr {max($width, [string length $name]+2)}]
  }
  puts "****************************************"
  puts "Report : Power"
  puts "Tool   : OpenSTA"
  puts "Power Unit: $unit"
  puts "Hierarchy depth: $levels"
  puts "Percentages relative to reported root instances."
  puts "Hierarchical rows include descendant power."
  puts "****************************************"
  set header [format "%-${width}s%16s%16s%16s%16s%10s" Instance Internal Switching Leakage Total "% Total"]
  set rule [string repeat - [string length $header]]
  puts $header
  puts $rule
  report_hier_power_visit {} 0 $children $rows $total $scale $digits $width $sort_by $hide_zero
  puts $rule
}
"""

# Support tools
TOOL_SNPS_PT = "snps_pt"
TOOL_OPENSTA = "opensta"
SUPPORTED_TOOLS = [TOOL_OPENSTA, TOOL_SNPS_PT]


# Class of A general purpose QREF Tcl writer
class QrefTclWriter:
    def __init__(self):
        # constants
        self.__CURRENT_PATH_KEYWORD_ = "[current_path]"
        self.__tool_ = ""
        # Internal data
        self.__design_name_ = ""
        self.__time_unit_ = ""
        self.__appvars_ = {}
        self.__localvars_ = {}
        self.__dbs_ = []
        self.__netlists_ = []
        self.__spefs_ = []
        self.__spef_modules_ = []
        self.__ocvs_ = []
        self.__sdcs_ = []
        self.__activities_ = {}
        self.__report_type_ = REPORT_TYPE_POWER
        self.__report_area_options_ = {}
        self.__report_benchmark_timing_files_ = {}
        self.__report_power_files_ = {}
        self.__report_custom_commands_ = []
        self.__report_timing_options_ = {}
        self.__report_timing_show_details_ = True
        self.__remove_time_stamp_ = True
        self.__session_name_ = ""

    def __check_valid_tool(self):
        if self.__tool_ not in SUPPORTED_TOOLS:
            raise Exception(
                f"Synthesis tool '{self.__tool_}' is not in the list of supported tools.\nExpect: {SUPPORTED_TOOLS}\n"
            )

    # Set the STA tool
    def set_tool(self, val):
        self.__tool_ = val

    def set_time_unit(self, val):
        self.__time_unit_ = val

    def set_design_name(self, val):
        self.__design_name_ = val

    def add_appvar(self, var, val):
        self.__appvars_[var] = val

    def add_localvar(self, var, val):
        self.__localvars_[var] = val

    def add_db(self, val):
        self.__dbs_.append(val)

    def add_netlist(self, val):
        self.__netlists_.append(val)

    def add_rc_parasitics(self, val, module=None):
        self.__spefs_.append(val)
        self.__spef_modules_.append(module)

    def add_sdc(self, val):
        self.__sdcs_.append(val)

    def set_purpose_report_area(self):
        self.__report_type_ = REPORT_TYPE_AREA

    def set_purpose_report_timing(self):
        self.__report_type_ = REPORT_TYPE_TIMING

    def set_purpose_report_benchmark_timing(self):
        self.__report_type_ = REPORT_TYPE_BENCHMARK_TIMING

    def set_remove_time_stamp(self, val):
        self.__remove_time_stamp_ = val

    def set_purpose_report_power(self):
        self.__report_type_ = REPORT_TYPE_POWER

    def set_report_area_file(self, val):
        self.__report_area_options_["file"] = val

    def add_report_power_file(self, rpt_name, rpt_fpath, rpt_cmd, rpt_no_ts):
        self.__report_power_files_[rpt_name] = [rpt_fpath, rpt_cmd, rpt_no_ts]

    def add_report_benchmark_timing_file(self, rpt_name, rpt_fpath, rpt_cmd, rpt_no_ts):
        self.__report_benchmark_timing_files_[rpt_name] = [rpt_fpath, rpt_cmd, rpt_no_ts]

    def set_report_timing_file(self, val):
        self.__report_timing_options_["file"] = val

    def set_report_timing_from_pin(self, val):
        self.__report_timing_options_["from_pin"] = val

    def set_report_timing_to_pin(self, val):
        self.__report_timing_options_["to_pin"] = val

    def set_report_timing_from_edge(self, val):
        self.__report_timing_options_["from_edge"] = val

    def set_report_timing_to_edge(self, val):
        self.__report_timing_options_["to_edge"] = val

    def set_report_timing_through_pin(self, val):
        self.__report_timing_options_["through_pin"] = val

    def set_report_timing_max_delay(self, val):
        self.__report_timing_options_["max_delay"] = val

    def set_report_timing_min_delay(self, val):
        self.__report_timing_options_["min_delay"] = val

    def set_report_timing_delay_type(self, val):
        self.__report_timing_options_["delay_type"] = val

    def set_report_timing_clock_group(self, val):
        self.__report_timing_options_["clock_group"] = val

    def set_report_timing_nworst(self, val):
        self.__report_timing_options_["nworst"] = val

    def set_report_timing_max_paths(self, val):
        self.__report_timing_options_["max_paths"] = val

    def set_report_timing_show_details(self, val):
        self.__report_timing_show_details_ = val

    def set_session_name(self, val):
        if val:
            self.__session_name_ = val

    def add_activity(self, ftype, fname, strip_path):
        self.__activities_["ftype"] = ftype
        self.__activities_["fname"] = fname
        self.__activities_["strip_path"] = strip_path

    def add_report_custom_command(self, cmd, rpt):
        cmd_info = {}
        cmd_info["command"] = cmd
        cmd_info["report"] = rpt
        self.__report_custom_commands_.append(cmd_info)

    # Create a line of comments
    def __write_comment_line(self, fp, line_str):
        fp.write("# " + line_str + "\n")

    # Create a line of appvar
    def __write_setvar_line(self, fp, var, val):
        fp.write("set " + var + " " + val + "\n")

    # Create a line of appvar
    def __write_read_db_line(self, fp, val):
        self.__check_valid_tool()
        if self.__tool_ == TOOL_SNPS_PT:
            fp.write("read_db " + val + "\n")
        if self.__tool_ == TOOL_OPENSTA:
            fp.write("read_liberty " + val + "\n")

    # Create a line of appvar
    def __write_read_verilog_line(self, fp, val):
        fp.write("read_verilog " + val + "\n")

    # Create a line of appvar
    def __write_snps_pt_read_spef_line(self, fp, module, val, verbose=False):
        cmd_line = "read_parasitics"
        cmd_line += " -keep_capacitive_coupling"
        if module:
            cmd_line += ' -path [get_cells "*/*" -filter "ref_name == ' + module + '"]'
        if verbose:
            cmd_line += " --verbose"
        fp.write(cmd_line + " " + val + "\n")

    # Create the lines to read parasitics
    def __write_opensta_read_spef_line(self, fp, module, val, verbose=False):
        cmd_line = "read_spef -keep_capacitive_coupling"
        if module:
            # OpenSTA's -path takes one instance, so loop over every instance of the module
            fp.write(f'set spef_insts [get_cells -quiet -filter "ref_name=={module}" "*/*"]\n')
            fp.write("if { [llength $spef_insts] == 0 } {\n")
            fp.write(f'  puts "Error: no instance of module {module} found to annotate"\n')
            fp.write("}\n")
            fp.write("foreach spef_inst $spef_insts {\n")
            fp.write(f"  {cmd_line} -path [get_full_name $spef_inst] {val}\n")
            fp.write("}\n")
        else:
            fp.write(f"{cmd_line} {val}\n")
        # OpenSTA has no verbose option: list the nets left without parasitics instead
        if verbose:
            fp.write("report_parasitic_annotation -report_unannotated\n")

    # Create a line of appvar
    def __write_link_design_line(self, fp, val):
        fp.write("link_design " + val + "\n")

    # Create a line of appvar
    def __write_read_sdc_line(self, fp, val):
        fp.write("read_sdc " + val + "\n")

    # Create a line of appvar
    def __write_source_tcl_line(self, fp, val):
        fp.write("source " + val + "\n")

    # Create a line of appvar
    def __write_snps_pt_read_activity_line(self, fp, ftype, fname, strip_path):
        if ftype == "saif":
            fp.write(f"read_saif {fname} -strip_path {strip_path}\n")
        elif ftype == "fsdb":
            fp.write(f"read_fsdb {fname} -strip_path {strip_path}\n")
        else:
            raise Exception(f"Invalid type of activity file '{ftype}'. Expect [ saif | fsdb ]!")

    # Create a line of report_power
    def __write_snps_pt_report_power_line(self, fp, fpath, cmds, no_ts):
        self.__write_comment_line(fp, "Create directories if not exist")
        fp.write(f"file mkdir {os.path.dirname(fpath)}\n")
        # If the keyword [current_path] appear in any command, we should not use redirect.
        file_in_cmd = False
        for cmd in cmds:
            if self.__CURRENT_PATH_KEYWORD_ in cmd:
                file_in_cmd = True
                break
        if not file_in_cmd:
            fp.write(f"redirect -file {fpath} " + "{\n")
        for cmd in cmds:
            curr_cmd = cmd
            if file_in_cmd:
                curr_cmd = curr_cmd.replace(self.__CURRENT_PATH_KEYWORD_, fpath)
            fp.write("\t" + curr_cmd + "\n")
        if not file_in_cmd:
            fp.write("}\n")
        if no_ts:
            fp.write(f"exec /bin/sh -c \"sed -i 's/.*Date.*/--removed--/g' {fpath}\"\n")

    # Create a line of report_power
    def __write_snps_pt_report_benchmark_timing_line(self, fp, fpath, cmds, no_ts):
        self.__write_comment_line(fp, "Create directories if not exist")
        fp.write(f"file mkdir {os.path.dirname(fpath)}\n")
        # If the keyword [current_path] appear in any command, we should not use redirect.
        file_in_cmd = False
        for cmd in cmds:
            if self.__CURRENT_PATH_KEYWORD_ in cmd:
                file_in_cmd = True
                break
        if not file_in_cmd:
            fp.write(f"redirect -file {fpath} " + "{\n")
        for cmd in cmds:
            curr_cmd = cmd
            if file_in_cmd:
                curr_cmd = curr_cmd.replace(self.__CURRENT_PATH_KEYWORD_, fpath)
            fp.write("\t" + curr_cmd + "\n")
        if not file_in_cmd:
            fp.write("}\n")
        if no_ts:
            fp.write(f"exec /bin/sh -c \"sed -i 's/.*Date.*/--removed--/g' {fpath}\"\n")

    def __write_snps_pt_report_custom_command_line(self, fp, cmd):
        self.__write_comment_line(fp, "Create directories if not exist")
        fpath = cmd["report"]
        fp.write(f"file mkdir {os.path.dirname(fpath)}\n")
        # If the keyword [current_path] appear in any command, we should not use redirect.
        file_in_cmd = False
        curr_cmd = cmd["command"]
        if self.__CURRENT_PATH_KEYWORD_ in curr_cmd:
            file_in_cmd = True
        if not file_in_cmd:
            fp.write(f"redirect -file {fpath} " + "{\n")
        if file_in_cmd:
            curr_cmd = curr_cmd.replace(self.__CURRENT_PATH_KEYWORD_, fpath)
        fp.write("\t" + curr_cmd + "\n")
        if not file_in_cmd:
            fp.write("}\n")

    # Class methods (paste inside the same class as the PrimeTime versions; needs `import os`)
    # Create a line to read switching activity
    def __write_opensta_read_activity_line(self, fp, ftype, fname, strip_path):
        readers = {"saif": "read_saif", "vcd": "read_vcd"}
        if ftype == "fsdb":
            raise Exception(
                "OpenSTA cannot read FSDB. Convert the file to VCD (e.g. with fsdb2vcd) "
                "and use type 'vcd'"
            )
        if ftype not in readers:
            raise Exception(f"Invalid type of activity file '{ftype}'. Expect [ saif | vcd ]!")
        # PrimeTime's -strip_path corresponds to OpenSTA's -scope
        scope = f" -scope {strip_path}" if strip_path else ""
        fp.write(f"{readers[ftype]}{scope} {fname}\n")

    # Write report commands, collecting their output in fpath
    def __write_opensta_report_block(self, fp, fpath, cmds, no_ts):
        self.__write_comment_line(fp, "Create directories if not exist")
        if os.path.dirname(fpath):
            fp.write(f"file mkdir {os.path.dirname(fpath)}\n")
        # If the keyword [current_path] appears in any command, the commands write the file themselves
        file_in_cmd = any(self.__CURRENT_PATH_KEYWORD_ in cmd for cmd in cmds)
        # OpenSTA has no 'redirect' block: log_begin/log_end copies all output to a file
        if not file_in_cmd:
            fp.write(f"log_begin {fpath}\n")
        for cmd in cmds:
            fp.write(cmd.replace(self.__CURRENT_PATH_KEYWORD_, fpath) + "\n")
        if not file_in_cmd:
            fp.write("log_end\n")
        # Mark edges as r/f like PrimeTime, instead of ^/v
        if no_ts:
            fp.write(r"exec sed -i -e {s| \^$| r|} -e {s| v$| f|} " + f'"{fpath}"\n')

    # Create a line of report_power
    # no_ts is unused: OpenSTA reports have no date line to remove
    def __write_opensta_report_power_line(self, fp, fpath, cmds, no_ts):
        self.__write_opensta_report_block(fp, fpath, cmds, no_ts)

    # Create a line of benchmark timing report
    def __write_opensta_report_benchmark_timing_line(self, fp, fpath, cmds, no_ts):
        indent = ""
        fp.write(textwrap.indent(OPENSTA_PTPX_STYLE, indent))
        self.__write_opensta_report_block(fp, fpath, cmds, no_ts)

    # Extract the variable name from a string. For example, variable ${a} -> a
    def __extract_tcl_var_name(self, var):
        ret = var
        ret = ret.lstrip("${")
        ret = ret.rstrip("}")
        return ret

    # Identify if a pin name contains ranged indices: for example, a[0:1]
    def __tcl_pin_contain_ranged_index(self, pin_name):
        if pin_name.endswith("]"):
            last_bracket_begin = pin_name.rfind("[")
            if last_bracket_begin == -1:
                raise Exception(
                    f"Invalid pin name '{pin_name}' which does not contain pair of brackets, i.e., '[]'!\n"
                )
            range_str = pin_name[last_bracket_begin + 1 : -1]
            return len(range_str.split(":")) == 2

        return False

    # Return the range of pin indices. For example, a[0:1] -> range(1)
    # When use this function, please run __tcl_pin_contain_ranged_index() first to ensure this is a valid pin name!
    # Otherwise, unexpected error/exceptions may occur!
    def __tcl_pin_range(self, pin_name):
        last_bracket_begin = pin_name.rfind("[")
        range_str = pin_name[last_bracket_begin + 1 : -1]
        pin_lsb = int(range_str.split(":")[0])
        pin_msb = int(range_str.split(":")[1])
        if pin_lsb > pin_msb:
            pin_lsb, pin_msb = pin_msb, pin_lsb
        return range(pin_lsb, pin_msb + 1)

    # Return the name (exclude the range) of a pin,  For example, a[0:1] -> a
    # When use this function, please run __tcl_pin_contain_ranged_index() first to ensure this is a valid pin name!
    # Otherwise, unexpected error/exceptions may occur!
    def __tcl_pin_name(self, pin_name):
        last_bracket_begin = pin_name.rfind("[")
        return pin_name[0:last_bracket_begin]

    # Generate the variable name of a through-pin group. For example, a, 1 -> a1
    def __through_pin_group_var_name(self, var_name, group_idx):
        return var_name + str(group_idx)

    # Generate the variable with a given variable. For example, a -> ${a}
    def __tcl_var(self, var_name):
        return "${" + var_name + "}"

    # Create a line of appvar
    def __write_snps_pt_report_timing_line(
        self,
        fp,
        rptf,
        from_pin,
        to_pin,
        thru_pin,
        from_edge,
        to_edge,
        max_delay,
        min_delay,
        delay_type,
        clock_group,
        nworst,
        max_paths,
        show_detailed_report,
        remove_time_stamp,
    ):
        # Define from-pin groups
        from_pin_group_var = self.__extract_tcl_var_name(FROM_PIN_GROUP)
        fp.write(f"set {from_pin_group_var} []\n")
        for curr_pin in from_pin:
            if (
                curr_pin.startswith("[get_pins")
                or curr_pin.startswith("[get_ports")
                or curr_pin.startswith("[get_clocks")
            ):
                fp.write(
                    f"set {from_pin_group_var} [add_to_collection {FROM_PIN_GROUP} {curr_pin}]\n"
                )
            elif self.__tcl_pin_contain_ranged_index(curr_pin):
                # Walk through the pin range if defined
                pin_name = self.__tcl_pin_name(curr_pin)
                for ipin in self.__tcl_pin_range(curr_pin):
                    fp.write(
                        f"set {from_pin_group_var} [add_to_collection {FROM_PIN_GROUP} [get_pins {pin_name}[{ipin}]]]\n"
                    )
            else:
                fp.write(
                    f"set {from_pin_group_var} [add_to_collection {FROM_PIN_GROUP} [get_pins {curr_pin}]]\n"
                )
        # Define to-pin groups
        to_pin_group_var = self.__extract_tcl_var_name(TO_PIN_GROUP)
        fp.write(f"set {to_pin_group_var} []\n")
        for curr_pin in to_pin:
            if (
                curr_pin.startswith("[get_pins")
                or curr_pin.startswith("[get_ports")
                or curr_pin.startswith("[get_clocks")
            ):
                fp.write(f"set {to_pin_group_var} [add_to_collection {TO_PIN_GROUP} {curr_pin}]\n")
            elif self.__tcl_pin_contain_ranged_index(curr_pin):
                # Walk through the pin range if defined
                pin_name = self.__tcl_pin_name(curr_pin)
                for ipin in self.__tcl_pin_range(curr_pin):
                    fp.write(
                        f"set {to_pin_group_var} [add_to_collection {TO_PIN_GROUP} [get_pins {pin_name}[{ipin}]]]\n"
                    )
            else:
                fp.write(
                    f"set {to_pin_group_var} [add_to_collection {TO_PIN_GROUP} [get_pins {curr_pin}]]\n"
                )
        # Define through-pin groups: different than from-pin and to-pin groups, through-pin may have more than 1 groups, each of which defines the sequence of through points on a timing path
        thru_pin_groups = []
        for curr_pin in thru_pin:
            group_idx = thru_pin.index(curr_pin)
            thru_pin_group_var = self.__through_pin_group_var_name(THROUGH_PIN_GROUP_VAR, group_idx)
            thru_pin_group = self.__tcl_var(thru_pin_group_var)
            fp.write(f"set {thru_pin_group_var} []\n")
            if (
                curr_pin.startswith("[get_pins")
                or curr_pin.startswith("[get_ports")
                or curr_pin.startswith("[get_clocks")
            ):
                fp.write(
                    f"set {thru_pin_group_var} [add_to_collection {thru_pin_group} {curr_pin}]\n"
                )
            elif self.__tcl_pin_contain_ranged_index(curr_pin):
                # Walk through the pin range if defined
                pin_name = self.__tcl_pin_name(curr_pin)
                for ipin in self.__tcl_pin_range(curr_pin):
                    fp.write(
                        f"set {thru_pin_group_var} [add_to_collection {thru_pin_group} [get_pins {pin_name}[{ipin}]]]\n"
                    )
            else:
                fp.write(
                    f"set {thru_pin_group_var} [add_to_collection {thru_pin_group} [get_pins {curr_pin}]]\n"
                )
            # Add the group to the list
            thru_pin_groups.append(thru_pin_group)
        if max_delay >= 0:
            fp.write(f"set_max_delay {max_delay} -from {FROM_PIN_GROUP} -to {TO_PIN_GROUP}\n")
        if min_delay >= 0:
            fp.write(f"set_min_delay {min_delay} -from {FROM_PIN_GROUP} -to {TO_PIN_GROUP}\n")
        fp.write("update_timing\n")
        fp.write("file mkdir " + os.path.dirname(rptf) + "\n")
        fp.write('redirect -file "' + rptf + '" {\n')
        report_timing_cmd = "report_timing"
        if from_edge not in PATH_SPEC_MAP.keys():
            raise Exception(
                f"Invalid from_edge '{from_edge}' defined! Expect one of {PATH_SPEC_MAP.keys()}"
            )
        if from_edge not in PATH_SPEC_MAP.keys():
            raise Exception(
                f"Invalid to_edge '{to_edge}' defined! Expect one of {PATH_SPEC_MAP.keys()}"
            )
        if from_pin:
            report_timing_cmd += f" -{PATH_SPEC_MAP[from_edge]}from " + FROM_PIN_GROUP
        if to_pin:
            report_timing_cmd += f" -{PATH_SPEC_MAP[to_edge]}to " + TO_PIN_GROUP
        # Path specification
        report_timing_cmd += " -path_type full_clock_expanded"
        if delay_type:
            if delay_type == "comb_max":
                report_timing_cmd += " -delay_type max"
            if delay_type == "comb_min":
                report_timing_cmd += " -delay_type min"
            if delay_type == "setup":
                report_timing_cmd += " -delay_type max"
            if delay_type == "hold":
                report_timing_cmd += " -delay_type min"
            if delay_type == "clk2q":
                report_timing_cmd += " -delay_type max"
        for thru_pin_group in thru_pin_groups:
            report_timing_cmd += f" -through {thru_pin_group}"
        if delay_type == "setup" or delay_type == "hold" or delay_type == "clk2q":
            if clock_group:
                report_timing_cmd += " -group " + clock_group
            else:
                raise Exception(
                    "Clock group must be specified when setup/hold time analysis is requested!"
                )
        report_timing_cmd += f" -nworst {nworst}"
        report_timing_cmd += f" -max_paths {max_paths}"
        if delay_type == "clk2q":
            report_timing_cmd += " -start_end_type reg_to_out"
        # Append options to show full details of the timing path
        if show_detailed_report:
            report_timing_cmd += DETAILED_REPORT_VAR
        fp.write("\t" + report_timing_cmd + "\n")
        fp.write("}\n")
        # Remove time stamp by default
        if remove_time_stamp:
            fp.write(f"exec /bin/sh -c \"sed -i 's/.*Date.*/--removed--/g' {rptf}\"\n")

    # Write the helper procs. Call once per script, before any read_sdc/source line
    def __write_opensta_procs(self, fp):
        fp.write(OPENSTA_DEEP_PINS_PROC)
        fp.write(OPENSTA_LEAF_PINS_PROC)
        fp.write(OPENSTA_HIER_POWER_PROC)

    # Turn "[get_pins a/b]" into "[deep_pins {a/b}]". Queries with options, and
    # patterns without a hierarchy level, are left as they are
    def __opensta_deep_query(self, query):
        match = re.fullmatch(r"\[get_pins\s+(?!-)\{?([^\s{}]+/[^\s{}]+?)\}?\]", query.strip())
        if not match:
            return query
        # Inside braces the bus brackets must not be escaped
        pattern = match.group(1).replace("\\[", "[").replace("\\]", "]")
        return f"[deep_pins {{{pattern}}}]"

    # Build a get_pins command. Brackets of bus indices are escaped so that
    # Tcl does not execute them as commands
    def __opensta_get_pins(self, pin):
        if not pin.startswith("{"):
            pin = re.sub(r"(?<!\\)([\[\]])", r"\\\1", pin)
        return f"[get_pins {pin}]"

    # Expand one user-defined pin into a list of Tcl object queries
    def __opensta_pin_queries(self, pin):
        if pin.startswith(("[get_pins", "[get_ports", "[get_clocks")):
            return [pin]
        if self.__tcl_pin_contain_ranged_index(pin):
            pin_name = self.__tcl_pin_name(pin)
            return [
                self.__opensta_get_pins(f"{pin_name}[{ipin}]") for ipin in self.__tcl_pin_range(pin)
            ]
        return [self.__opensta_get_pins(pin)]

    # Create the OpenSTA commands to report one timing path specification
    def __write_opensta_report_timing_line(
        self,
        fp,
        rptf,
        from_pin,
        to_pin,
        thru_pin,
        from_edge,
        to_edge,
        max_delay,
        min_delay,
        delay_type,
        clock_group,
        nworst,
        max_paths,
        show_detailed_report,
        remove_time_stamp,  # Unused: OpenSTA reports have no date line to remove
    ):
        # Validate inputs before writing anything
        if from_edge not in PATH_SPEC_MAP:
            raise Exception(
                f"Invalid from_edge '{from_edge}' defined! Expect one of {PATH_SPEC_MAP.keys()}"
            )
        if to_edge not in PATH_SPEC_MAP:
            raise Exception(
                f"Invalid to_edge '{to_edge}' defined! Expect one of {PATH_SPEC_MAP.keys()}"
            )
        is_clocked = delay_type in ("setup", "hold", "clk2q")
        if is_clocked and not clock_group:
            raise Exception(
                "Clock group must be specified when setup/hold time analysis is requested!"
            )

        fp.write(OPENSTA_LEAF_PINS_PROC)
        required_groups = []

        # from_pin and to_pin entries are Tcl queries such as "[get_pins ...]".
        # Pins are mapped to leaf pins; ports and clocks are used as they are
        for points, group in ((from_pin, FROM_PIN_GROUP), (to_pin, TO_PIN_GROUP)):
            group_var = self.__extract_tcl_var_name(group)
            fp.write(f"set {group_var} {{}}\n")
            for query in points:
                if query.startswith("[get_pins"):
                    query = f"[inner_leaf_pins {self.__opensta_deep_query(query)}]"
                    fp.write(f"set {group_var} [concat {group} {query}]\n")
                elif self.__tcl_pin_contain_ranged_index(query):
                    pin_name = self.__tcl_pin_name(query)
                    for ipin in self.__tcl_pin_range(query):
                        query = f"[inner_leaf_pins [deep_pins {{{pin_name}[{ipin}]}}]]"
                        fp.write(f"set {group_var} [concat {group} {query}]\n")
                else:
                    fp.write(f"set {group_var} [concat {group} {query}]\n")
            if points:
                required_groups.append(group)

        # Through points may be hierarchical pins. Each entry is a separate -through group
        thru_pin_groups = []
        for group_idx, curr_pin in enumerate(thru_pin):
            group_var = self.__through_pin_group_var_name(THROUGH_PIN_GROUP_VAR, group_idx)
            group = self.__tcl_var(group_var)
            fp.write(f"set {group_var} {{}}\n")
            for query in self.__opensta_pin_queries(curr_pin):
                if query.startswith("[get_pins"):
                    query = f"[inner_leaf_pins {self.__opensta_deep_query(query)}]"
                    fp.write(f"set {group_var} [concat {group} {query}]\n")
                elif self.__tcl_pin_contain_ranged_index(query):
                    pin_name = self.__tcl_pin_name(query)
                    for ipin in self.__tcl_pin_range(query):
                        query = f"[inner_leaf_pins [deep_pins {{{pin_name}[{ipin}]}}]]"
                        fp.write(f"set {group_var} [concat {group} {query}]\n")
                else:
                    fp.write(f"set {group_var} [concat {group} {query}]\n")
            thru_pin_groups.append(group)
            required_groups.append(group)

        # An empty group must not silently widen or drop the report
        indent = ""
        if required_groups:
            cond = " || ".join(f"[llength {group}] == 0" for group in required_groups)
            fp.write(f"if {{ {cond} }} {{\n")
            fp.write(f'  puts "Error: no pins found for timing report {rptf}"\n')
            fp.write("} else {\n")
            indent = "  "

        endpoints = ""
        if from_pin:
            endpoints += f" -from {FROM_PIN_GROUP}"
        if to_pin:
            endpoints += f" -to {TO_PIN_GROUP}"
        if endpoints:
            if max_delay >= 0:
                fp.write(f"{indent}set_max_delay {max_delay}{endpoints}\n")
            if min_delay >= 0:
                fp.write(f"{indent}set_min_delay {min_delay}{endpoints}\n")

        fp.write(textwrap.indent(OPENSTA_PTPX_STYLE, indent))
        cmd = "report_checks"
        if from_pin:
            cmd += f" -{PATH_SPEC_MAP[from_edge]}from {FROM_PIN_GROUP}"
        if to_pin:
            cmd += f" -{PATH_SPEC_MAP[to_edge]}to {TO_PIN_GROUP}"
        # OpenSTA has no -start_end_type: restrict clk2q by its start and end points
        if delay_type == "clk2q":
            if not from_pin:
                cmd += " -from [all_registers -clock_pins]"
            if not to_pin:
                cmd += " -to [all_outputs]"
        for group in thru_pin_groups:
            cmd += f" -through {group}"
        if delay_type in ("comb_max", "setup", "clk2q"):
            cmd += " -path_delay max"
        elif delay_type in ("comb_min", "hold"):
            cmd += " -path_delay min"
        if is_clocked:
            cmd += f" -path_group {clock_group}"
        # nworst: paths per endpoint. max_paths: paths per path group
        cmd += f" -endpoint_path_count {nworst} -group_path_count {max_paths}"
        cmd += " -format full_clock_expanded"
        if show_detailed_report:
            cmd += OPENSTA_DETAILED_REPORT_OPTS

        rpt_dir = os.path.dirname(rptf)
        if rpt_dir:
            fp.write(f'{indent}file mkdir "{rpt_dir}"\n')
        fp.write(f'{indent}{cmd} > "{rptf}"\n')
        # Mark edges as r/f like PrimeTime, instead of ^/v
        fp.write(indent + r"exec sed -i -e {s| \^$| r|} -e {s| v$| f|} " + f'"{rptf}"\n')
        if indent:
            fp.write("}\n")

    # Create a line of appvar
    def __write_search_path_line(self, fp):
        search_path_val = "*"
        for db in self.__dbs_:
            search_path_val += " " + os.path.dirname(db)
        self.__write_setvar_line(fp, CMD_SEARCH_PATH, '"' + search_path_val + '"')

    # Create a line of appvar
    def __write_link_path_line(self, fp):
        link_path_val = "*"
        for db in self.__dbs_:
            link_path_val += " " + os.path.basename(db)
        self.__write_setvar_line(fp, CMD_LINK_PATH, '"' + link_path_val + '"')

    def __write_switch_design_line(self, fp, val):
        fp.write(f"current_design {val}\n")

    def __write_update_power_line(self, fp):
        fp.write(f"update_power\n")

    def __write_update_timing_line(self, fp):
        fp.write(f"update_timing\n")

    # Create a line of save_session
    def __write_save_session(self, fp, val):
        fp.write(f"save_session {val}\n")

    # Create a line of appvar
    def __write_exit_line(self, fp):
        fp.write("exit\n")

    def __write_units_line(self, fp):
        self.__check_valid_tool()
        if self.__tool_ == TOOL_SNPS_PT:
            fp.write(f"set_units -time {self.__time_unit_}\n")
        if self.__tool_ == TOOL_OPENSTA:
            fp.write(f"set_cmd_units -time {self.__time_unit_}\n")

    # Write content to a file
    def __write_for_snps_pt(self, fname):
        with open(fname, "w") as o_tcl_f:
            # Write appvar
            self.__write_comment_line(o_tcl_f, "Application Variables")
            for var in self.__appvars_.keys():
                self.__write_setvar_line(o_tcl_f, var, self.__appvars_[var])

            # Write global paths
            self.__write_comment_line(o_tcl_f, "Global paths")
            self.__write_search_path_line(o_tcl_f)
            self.__write_link_path_line(o_tcl_f)

            # Write local var
            self.__write_comment_line(o_tcl_f, "Local Variables")
            for var in self.__localvars_.keys():
                self.__write_setvar_line(o_tcl_f, var, self.__localvars_[var])
            # Read db
            self.__write_comment_line(o_tcl_f, "Read technology files")
            for var in self.__dbs_:
                self.__write_read_db_line(o_tcl_f, var)
            # Read verilog
            self.__write_comment_line(o_tcl_f, "Read design files")
            for var in self.__netlists_:
                self.__write_read_verilog_line(o_tcl_f, var)
            # Link: Use the first design name. Other design names will be switched during reporting phase
            self.__write_link_design_line(o_tcl_f, self.__design_name_)

            # Write unit
            self.__write_comment_line(o_tcl_f, "Apply the following units")
            self.__write_units_line(o_tcl_f)

            # Read spef
            self.__write_comment_line(o_tcl_f, "Read RC parasitic files")
            for var in self.__spefs_:
                f_idx = self.__spefs_.index(var)
                self.__write_snps_pt_read_spef_line(o_tcl_f, self.__spef_modules_[f_idx], var)

            # Read sdc
            self.__write_comment_line(o_tcl_f, "Read SDC files")
            for var in self.__sdcs_:
                if var.endswith(".tcl"):
                    self.__write_source_tcl_line(o_tcl_f, var)
                elif var.endswith(".sdc"):
                    self.__write_read_sdc_line(o_tcl_f, var)
                else:
                    raise Exception("Invalid file format for sdc file. Expect postfix [sdc|tcl]!")
            # Read activity
            if self.__report_type_ == REPORT_TYPE_POWER:
                self.__write_comment_line(o_tcl_f, "Read activity files")
                if len(self.__activities_):
                    self.__write_snps_pt_read_activity_line(
                        o_tcl_f,
                        self.__activities_["ftype"],
                        self.__activities_["fname"],
                        self.__activities_["strip_path"],
                    )
            # Report power
            if self.__report_type_ == REPORT_TYPE_POWER:
                self.__write_comment_line(o_tcl_f, "Update power")
                self.__write_update_power_line(o_tcl_f)
                self.__write_comment_line(o_tcl_f, "Report power data to file")
                for rpt_name in self.__report_power_files_.keys():
                    self.__write_snps_pt_report_power_line(
                        o_tcl_f,
                        self.__report_power_files_[rpt_name][0],
                        self.__report_power_files_[rpt_name][1],
                        self.__report_power_files_[rpt_name][2],
                    )

            # Report benchmark timing
            if self.__report_type_ == REPORT_TYPE_BENCHMARK_TIMING:
                self.__write_comment_line(o_tcl_f, "Update timing")
                self.__write_update_timing_line(o_tcl_f)
                self.__write_comment_line(o_tcl_f, "Report benchmark timing data to file")
                for rpt_name in self.__report_snps_pt_benchmark_timing_files_.keys():
                    self.__write_report_benchmark_timing_line(
                        o_tcl_f,
                        self.__report_benchmark_timing_files_[rpt_name][0],
                        self.__report_benchmark_timing_files_[rpt_name][1],
                        self.__report_benchmark_timing_files_[rpt_name][2],
                    )
            # Report timing
            if self.__report_type_ == REPORT_TYPE_TIMING and self.__report_timing_options_:
                self.__write_comment_line(o_tcl_f, "Report timing to file")
                self.__write_snps_pt_report_timing_line(
                    o_tcl_f,
                    self.__report_timing_options_["file"],
                    self.__report_timing_options_["from_pin"],
                    self.__report_timing_options_["to_pin"],
                    self.__report_timing_options_["through_pin"],
                    self.__report_timing_options_["from_edge"],
                    self.__report_timing_options_["to_edge"],
                    self.__report_timing_options_["max_delay"],
                    self.__report_timing_options_["min_delay"],
                    self.__report_timing_options_["delay_type"],
                    self.__report_timing_options_["clock_group"],
                    self.__report_timing_options_["nworst"],
                    self.__report_timing_options_["max_paths"],
                    self.__report_timing_show_details_,
                    self.__remove_time_stamp_,
                )

            # Add custom report commands
            if self.__report_custom_commands_:
                self.__write_comment_line(o_tcl_f, "Report custom commands to file")
            for cust_cmd in self.__report_custom_commands_:
                self.__write_report_custom_command_line(o_tcl_f, cust_cmd)

            # Save session
            if self.__session_name_:
                self.__write_save_session(o_tcl_f, self.__session_name_)
            # Finish
            self.__write_exit_line(o_tcl_f)

    # Write content to a file
    def __write_for_opensta(self, fname):
        with open(fname, "w") as o_tcl_f:
            # Include utility functions
            self.__write_opensta_procs(o_tcl_f)
            # Read liberty
            self.__write_comment_line(o_tcl_f, "Read technology files")
            for var in self.__dbs_:
                self.__write_read_db_line(o_tcl_f, var)
            # Read verilog
            self.__write_comment_line(o_tcl_f, "Read design files")
            for var in self.__netlists_:
                self.__write_read_verilog_line(o_tcl_f, var)
            # Link: Use the first design name. Other design names will be switched during reporting phase
            self.__write_link_design_line(o_tcl_f, self.__design_name_)

            # Write unit
            self.__write_comment_line(o_tcl_f, "Apply the following units")
            self.__write_units_line(o_tcl_f)

            # Read spef
            self.__write_comment_line(o_tcl_f, "Read RC parasitic files")
            for var in self.__spefs_:
                f_idx = self.__spefs_.index(var)
                self.__write_opensta_read_spef_line(o_tcl_f, self.__spef_modules_[f_idx], var)

            # Read sdc
            self.__write_comment_line(o_tcl_f, "Read SDC files")
            for var in self.__sdcs_:
                if var.endswith(".tcl"):
                    self.__write_source_tcl_line(o_tcl_f, var)
                elif var.endswith(".sdc"):
                    self.__write_read_sdc_line(o_tcl_f, var)
                else:
                    raise Exception("Invalid file format for sdc file. Expect postfix [sdc|tcl]!")
            # Read activity
            if self.__report_type_ == REPORT_TYPE_POWER:
                self.__write_comment_line(o_tcl_f, "Read activity files")
                if len(self.__activities_):
                    self.__write_opensta_read_activity_line(
                        o_tcl_f,
                        self.__activities_["ftype"],
                        self.__activities_["fname"],
                        self.__activities_["strip_path"],
                    )
            # Report power
            if self.__report_type_ == REPORT_TYPE_POWER:
                self.__write_comment_line(o_tcl_f, "Report power data to file")
                for rpt_name in self.__report_power_files_.keys():
                    self.__write_opensta_report_power_line(
                        o_tcl_f,
                        self.__report_power_files_[rpt_name][0],
                        self.__report_power_files_[rpt_name][1],
                        self.__report_power_files_[rpt_name][2],
                    )

            # Report benchmark timing
            if self.__report_type_ == REPORT_TYPE_BENCHMARK_TIMING:
                self.__write_comment_line(o_tcl_f, "Report benchmark timing data to file")
                for rpt_name in self.__report_benchmark_timing_files_.keys():
                    self.__write_opensta_report_benchmark_timing_line(
                        o_tcl_f,
                        self.__report_benchmark_timing_files_[rpt_name][0],
                        self.__report_benchmark_timing_files_[rpt_name][1],
                        self.__report_benchmark_timing_files_[rpt_name][2],
                    )
            # Report timing
            if self.__report_type_ == REPORT_TYPE_TIMING and self.__report_timing_options_:
                self.__write_comment_line(o_tcl_f, "Report timing to file")
                self.__write_opensta_report_timing_line(
                    o_tcl_f,
                    self.__report_timing_options_["file"],
                    self.__report_timing_options_["from_pin"],
                    self.__report_timing_options_["to_pin"],
                    self.__report_timing_options_["through_pin"],
                    self.__report_timing_options_["from_edge"],
                    self.__report_timing_options_["to_edge"],
                    self.__report_timing_options_["max_delay"],
                    self.__report_timing_options_["min_delay"],
                    self.__report_timing_options_["delay_type"],
                    self.__report_timing_options_["clock_group"],
                    self.__report_timing_options_["nworst"],
                    self.__report_timing_options_["max_paths"],
                    self.__report_timing_show_details_,
                    self.__remove_time_stamp_,
                )

            # Add custom report commands
            if self.__report_custom_commands_:
                self.__write_comment_line(o_tcl_f, "Report custom commands to file")
            for cust_cmd in self.__report_custom_commands_:
                self.__write_report_custom_command_line(o_tcl_f, cust_cmd)

            # Save session
            if self.__session_name_:
                logging.info(f"Session is not supported by OpenSTA. Save session is dropped")
            # Finish
            self.__write_exit_line(o_tcl_f)

    # Write content to a file
    def write(self, fname):
        self.__check_valid_tool()
        if self.__tool_ == TOOL_SNPS_PT:
            self.__write_for_snps_pt(fname)
        elif self.__tool_ == TOOL_OPENSTA:
            self.__write_for_opensta(fname)

    # Clear all the data
    def clear(self):
        self.__init__()
