.. _file_format_benchmark_timing_task_file:

Task File - Benchmark Timing (.yaml)
====================================

.. note:: This part only includes specific syntax for benchmark timing analysis. You still need common syntax to complete a task file. See details in :ref:`file_format_task_file`

An example of file designed for report benchmark timing is shown as follows.

.. literalinclude:: example_report_benchmark_timing_summary_task.yaml
  :language: yaml

Report Benchmark Timing Tasks
-----------------------------

Report benchmark timing tasks should be defined under the ``report_benchmark_timing`` section.
Each task should constain the following information.

.. option:: name="<string>"

  Specify the unique name for this report power task. The name will be used to create runtime directory

.. option:: tool="<string>"

  Specify the name of the STA tool to be used in the report timing task. Must be a valid tool name in the tool configuration file.

.. option:: design="<string>"

  Specify the design name which the report power task should consider. It is not necessary to be the top-level module

.. option:: benchmark="<string>"

  Specify a list of the HDL design name that have been mapped to the FPGA 

.. note:: Bitstream file may be required in both time-based analysis to help convergency and averaged analysis to infer switching activities!

.. option:: base="<string>"

  Specify the base bitstream file that is generated for the mapped HDL design. Only the XML-based bitstream file is considered.

  .. note:: The gzipped XML-based bitstream file is also supported!

.. option:: value="<string>"

  Specify the bitstream file which contains values only for for the mapped HDL design. Only the XML-based bitstream file is considered.

Reports
-------

In each step, the output reports should be defined under the ``reports`` section.
Each report should contain the following information

.. option:: name="<string>"

  Specify the unique name for this save data.

.. option:: path="<string>"

  Specify the path to the output file

  .. code-block::
   
    path: "reports/[current_task_name]/[current_benchmark]_by_hierarchy.rpt"
  
  .. note:: Here [current_task_name] and [current_benchmark] refer to the current task name under report power,

.. option:: command="<list>"

  List the commands to run in Qref when creating a report file. The commands will be executed serially.
  For example,

.. code-block::

  command:
    - "report_timing -nosplit"

.. note:: You may use the keyword ``[current_path]`` to replace the ``path`` in the commands. For example,In the current example, this means and2_dynamic

.. option:: remove_time_stamp="<bool>"

  Remove the time stamp in the resulting report files.


Timing Summary Tasks
--------------------

Report timing summary tasks should be defined under the ``timing_summary`` section.
Refer to the :ref:`file_format_timing_task_file_timing_summary` for details
