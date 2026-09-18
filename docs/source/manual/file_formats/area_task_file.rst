.. _file_format_area_task_file:

Task File - Area (.yaml)
========================

.. note:: This part only includes specific syntax for area analysis. You still need common syntax to complete a task file. See details in :ref:`file_format_task_file`

An example of file designed for report area tasks is shown as follows.

.. literalinclude:: example_report_area_task.yaml
  :language: yaml

Report-area tasks should be defined under the ``report_area`` section.
Each task should constain the following information.

.. option:: name="<string>"

  Specify the unique name for this report area task. The name will be used to create runtime directory

.. option:: current_design="<string>"

  Specify the design name which the report area task should consider. It is not necessary to be the top-level module

.. option:: report_file="<string>"

  Specify the path to output report file by PTPX

  .. note:: Use keyword ``[current_design]`` in the path to customize the report file name. For example, when applied to ``current_design=tileA", ``./report/[current_design]_area.rpt" will be converted to ``./report/tileA_area.rpt``

.. option:: remove_time_stamp="<bool>"

  Specify if the time stamp in the report file will be removed or not
