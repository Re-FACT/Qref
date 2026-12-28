.. _file_format_timing_task_file:

Task File - Timing (.yaml)
==========================

.. note:: This part only includes specific syntax for timing analysis. You still need common syntax to complete a task file. See details in :ref:`file_format_task_file`

An example of file designed for report timing tasks is shown as follows.

.. literalinclude:: example_report_timing_task.yaml
  :language: yaml

Report Timing Tasks
-------------------

Report timing tasks should be defined under the ``report_timing`` section.
Each task should contain the following information.

.. option:: name="<string>"

  Specify the unique name for this report timing task. The name is used to create the runtime directory.

  .. note:: Use keyword  ``[current_task_name]`` in the path to customize the report file name. For example, when applied to name="cbx", "./report/[current_task_name]/area.rpt" will be converted to "./report/cbx/area.rpt"

.. option:: tool="<string>"

  Specify the name of the STA tool to be used in the report timing task. Must be a valid tool name in the tool configuration file.

.. option:: current_design="<list>"

  Specify the list of design names to analyze. Each name identifies a module in the netlist; it need not be the top-level module.
  For example,

.. code-block:: yaml

  current_design:
    - "tile_main"
    - "tile_sub"
    - "tile_bottom"

.. option:: save_session="<string>"

  When defined, the analysis flow will be saved to a disk as a session. Easy for user to quickly reload and continue analysis. Session name can be customized through the string. For example,

.. code-block:: yaml

  save_session: my_session

Timing Path
^^^^^^^^^^^

User can define the timing paths with details starting point, ending points, based on which ``report_timing`` command will be auto generated. This is suitable for timing extraction on specific paths

.. option:: report_file="<string>"

  Specify the path to output report file by Qref. When there are multiple design names, a report file path without keyword ``[current_design]`` will result in all the timing results are in the same file. Use the keyword ``[current_design]`` to separate the timing results into individual files

  .. note:: Use keyword ``[current_design]`` in the path to customize the report file name. For example, when ``current_design`` is ``tileA``, ``./report/[current_design]_timing.rpt`` will be converted to ``./report/tileA_timing.rpt``

  .. note:: Use keyword ``[netlist_type]`` in the path to customize the report file name. For example, when ``gl`` is defined as the type of netlist (see details in :ref:`file_format_task_file_netlist_section`), ``./report/[netlist_type]/timing.rpt`` will be converted to ``./report/gl/timing.rpt``

.. option:: remove_time_stamp="<bool>"

  Specify whether to remove the timestamp from the report file.

.. option:: from_pin="<list>"

  Specify the pins which are the starting points of the timing paths which the report timing task should consider. Users can define multiple pins as a list. For instance

  .. code-block:: yaml

      from_pin:
        - [get_pins CellA/inputA*]
        - CellA/inputB*

  .. note:: If pin is defined as ``[get_pins <pin_name>]``, the pin will be added to the group of starting points of the timing path.

  .. note:: If pin is defined without ``get_pins``, the pin existence will be checked, before being added to the group of starting points of the timing path. We also support bus definition in such case. For example, ``cellA/inputB[3:5]``. Each pin in the bus will pass through ``get_pins`` check and then be added to the group of starting points

.. option:: from_edge="<string>"

  Can be [ ``rise`` | ``fall`` | ``both`` ]. Specify the edge type to be considered when analyzing the starting point of a timing path. Typically useful in clock paths. By default, it is ``both``, indicating both rising and falling edges should be considered.

.. option:: to_pin="<list>"

  Specify the pins which are the ending points of the timing paths which the report timing task should consider. The syntax is the same as ``from_pin``

.. option:: to_edge="<string>"

  Can be [ ``rise`` | ``fall`` | ``both`` ]. Specify the edge type to be considered when analyzing the end point of a timing path. Typically useful in clock paths. By default, it is ``both``, indicating both rising and falling edges should be considered.

.. option:: through_pin="<list>"

  Specify the pins which are through points of the timing paths which the report timing task should consider. The syntax is the same as ``from_pin``

  .. note:: The sequence of the through pins in the list matters! It determines the sequence of through points which Qref will follow when analyzing a given timing path. For example, the following code forces a report timing task which starts from ``input_a`` and ends to ``input_b``, which should go through first either ``pin_c[0]`` or ``pin_c[1]``, and then ``pin_d``.

  .. code-block:: yaml

      from_pin:
         - [get_pins input_a]
      to_pin:
         - [get_pins input_b]
      through_pin:
         - [get_pins pin_c[0:1]]
         - [get_pins pin_d]

.. option:: max_delay="<float>"

  Specify the maximum delay between the starting points ``from_pin`` and ending points ``to_pin`` of the timing paths

.. option:: min_delay="<float>"

  Specify the minimum delay between the starting points ``from_pin`` and ending points ``to_pin`` of the timing paths

.. option:: delay_type="<string>"

  Specify the type of the timing paths which the report timing task should consider. Accept the following:

  - ``comb_max`` represents the maximum delay of a combinational timing path
  - ``comb_min`` represents the minimum delay of a combinational timing path
  - ``setup`` represents the setup-time of an in-reg or reg-to-reg timing path
  - ``hold`` represents the hold-time of an in-reg or reg-to-reg timing path

  When the delay type of setup or hold time is specified, users must provide the clock group related to the timing paths using the syntax ``clock_group``

.. option:: clock_group="<string>"

  Specify the clock group associated with the timing paths. This is required for ``setup`` and ``hold`` analyses.

.. option:: nworst="<int>"

  Specify the number of worst paths per endpoint to request. The total number of paths is also limited by ``max_paths``. Use the timing summary task (see details in :ref:`file_format_task_file_timing_summary`) to extract the timing values for better data visibility

.. option:: max_paths="<int>"

  Specify the maximum number of paths to include in the timing report. Use the timing summary task (see details in :ref:`file_format_task_file_timing_summary`) to extract the timing values for better data visibility

.. option:: sdc="<list>" 

  Specify the list of SDC or Tcl files to source for this timing task, in the order listed.
  Currently, we support files whose names end with ``.tcl`` or ``.sdc``.
  For example,

.. code-block:: yaml
  
  sdc:
    - sdc/user_case1.sdc
    - sdc/user_case2.sdc
    - sdc/user_case3.tcl

.. option:: bitstream

  For each task, a bitstream file can be applied. Specify the file paths to the base and value files through the syntax ``base`` and ``value`` . This is similar to the bitstream files used in report-power tasks. See details in :ref:`file_format_power_task_file`

  For example,

.. code-block:: yaml
  
  bitstream:
    base: sdc/base_bitstream.xml
    value: sdc/value_bitstream.xml

.. option:: bitstream: base="<string>"

  Specify the base bitstream file that is generated for the mapped HDL design. Only the XML-based bitstream file is considered.

  .. note:: The gzipped XML-based bitstream file is also supported!

.. option:: bitstream: value="<string>"

  Specify the bitstream file which contains values only for the mapped HDL design. Only the XML-based bitstream file is considered.

.. option:: show_details="<bool>"

  Specify if the timing report should include full details, such as net information, capacitance, etc. By default, this is on. Turn off depending on your needs. For example:

.. code-block:: yaml

  show_details: False

Custom Command
^^^^^^^^^^^^^^

User can define a number of custom command to check timing without defining detailed paths. This is suitable for timing violation checks for a complete design.

Each command must specify a report file to which its output is redirected. The commands below illustrate the syntax; command availability and options depend on the selected STA tool.

For example:

.. code-block::

    custom_commands:
      - command: "report_timing -delay max -path_type full_clock_expanded -max_paths 2000 -nworst 20 -derate"
        report: "reports/[current_design]/[current_task_name]/tile_clb_clk_timing_setup.rpt"
      - command: "report_timing -delay min -path_type full_clock_expanded -slack_lesser_than 0.00 -max_paths 2000 -nworst 20"
        report: "reports/[current_design]/[current_task_name]/tile_clb_clk_timing_hold.rpt"
      - command: "report_qor -pba_mode [get_app_option_value -name time.pba_optimization_mode] -nosplit"
        report: "reports/[current_design]/[current_task_name]/tile_clb_qor.rpt"

.. option:: command="<string>"

  Define the report command to run. Support reserved words

.. option:: report="<string>"

  Define the full path to the report file where the command output will be redirected. Support reserved words

.. _file_format_timing_task_file_timing_summary:

Timing Summary Tasks
--------------------

Report timing summary tasks should be defined under the ``timing_summary`` section.

.. note:: Timing summary requires report timing tasks to be defined in the configuration file (see details in :ref:`file_format_task_file_report_timing`)

An example of file designed for report timing summary tasks is shown as follows.

.. literalinclude:: example_report_timing_summary_task.yaml
  :language: yaml

Another example of file designed for report benchmark timing summary tasks is shown as follows.

.. literalinclude:: example_report_benchmark_timing_summary_task.yaml
  :language: yaml

Timing summary files will be generated for each defined timing summary task. The following output formats are available:

- spreadsheet (``.csv``): List all the timing values (related to the keyword timing_data defined under each timing task) that can be extracted from the timing reports. This will include maximum, minimum and average. 
- variables (``.yaml``): This is consistent with the design variables required by eFPGA architecture description. Efficiently reduce the manual effort on timing back-annotation. 

.. note:: the YAML file is used by eFPGA architecture decription for timing annotation. YAML generation can speed up timing annotation. 

Each task should contain the following information.

.. option:: name="<string>"

  Specify the unique name for this timing summary task.

.. option:: table="<string>"

  Specify the file name of spreadsheet to be outputted by the timing summary task. See the spreadsheet format for details.

.. option:: barchart="<string>"

  Specify the file name of bar chart to be outputted by the timing summary task. The bar chart is extracted from the data in spreadsheet
  
.. figure:: ./clb_xbar_bar.png
   :width: 100 %
   :alt: A bar chart example

   The bar chart shows the delay taken by each individual path.

.. option:: histogram="<string>"

  Specify the file name of histogram to be outputted by the timing summary task. The histogram is extracted from the data in spreadsheet

.. figure:: ./clb_xbar_dist.png
  :width: 100%
  :alt: A histogram example
  
  The histogram shows the distribution of delay among all the paths. In this example it shows that the distribution peaked at 0.15ns & 0.3ns. Which is consistent with the bar chart above.

.. option:: yaml: name="<string>"

  Specify the file name of variables to be outputted by the timing summary task. See the variables format for details.

.. option:: yaml: append="<bool>"

  Specify if the data will be appended to the selected YAML file. 

.. note:: Different timing summary tasks from different configuration can write to the same YAML file.  

.. option:: yaml: variable="<list>"

  Specify the list of variable names to appear in the summary YAML file.

.. option:: yaml: timing_data="<string>"

  Specify the timing data to extract. This is useful when some case requires hold time or setup time to be annotated. Alternatives are [ ``arrival time`` | ``required time``| ``slack`` ]

.. option:: yaml: data_type="<string>"

  Select the aggregation across the extracted timing values in all reports: ``Max``, ``Average`` or ``Min``.  

.. option:: yaml: scale_factor="<float>"

  In the summary file (.yaml), apply a scaling factor on the timing value that is extracted from reports. For example, a required time of ``1ns`` is extracted from report, and a scaling factor of ``1.1`` is defined, the final timing value appears in the summary file will be ``1.1ns``. By default, the scaling factor is set to ``1.0``

.. note:: Either ``timing_tasks`` or ``benchmark_timing_tasks`` should be defined!

.. option:: timing_tasks="<list>"

  Specify the names of report timing tasks from which this summary should extract timing. All the report files under the selected timing task will be parsed. 

.. note:: Must be a valid name defined in :ref:`file_format_task_file_report_timing`

.. option:: benchmark_timing_tasks="<list>"

  Specify the names of report benchmark timing tasks from which this summary should extract timing. All the report files under the selected benchmark timing task will be parsed. 

.. note:: Must be a valid name defined in :ref:`file_format_task_file_report_benchmark_timing`

.. code-block::

   benchmark_timing_tasks:
     - "and2_sta.fpga_top.timing_report" # The format is <task_name>.<design_name>.<report_name>

Another example of file designed for report timing summary tasks (focus on csv reports) is shown as follows.

.. literalinclude:: example_report_timing_summary_task_csv.yaml
  :language: yaml

.. option:: csv: name="<string>"

  Specify the file name of variables to be outputted by the timing summary task. See the variables format for details.

.. option:: csv: append="<bool>"

  Specify if the data will be appended to the selected CSV file. When appending to an existing file, the head row is not included

.. note:: Different timing summary tasks from different configuration can write to the same CSV file.

.. option:: csv: variable="<list>"

  The variable name will appear in the summary file (.csv). A list of variables can be provided.

.. option:: csv: timing_data="<string>"

  Specify the timing data to extract. This is useful when some case requires hold time or setup time to be annotated. Alternatives are [ ``arrival time`` | ``required time``| ``slack`` ]

.. option:: allow_unconstrained_path="<bool>"

  By default, paths are expected to be constrained, and the report must include data required time and slack. When enabled, data required time and slack are not necessary in the timing reports. For unconstrained paths, the data required time is set to 0
