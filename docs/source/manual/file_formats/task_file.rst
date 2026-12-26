.. _file_format_task_file:

Task File (.yaml)
=================

The task file aims to provide a standard way for users to create a Qref task run. 
The task file is the key input file for users to craft, before running a Qref task.
The task file contains essential information required to set up Qref scripts.

Due to various purpose on Qref, this part includes only commonly used syntax. 
For specific task objective, please find details in 

- Area analysis: :ref:`file_format_area_task_file`
- Timing analysis: :ref:`file_format_timing_task_file`
- Power analysis: :ref:`file_format_power_task_file`

Device-related Syntax
---------------------

Device-related information should be defined under the ``device`` section

.. option:: name="<string>"

  A unique name of the eFPGA device.

.. option:: version="<string>"

  An unique version of the eFPGA device 

.. note:: The device name and version are pre-defined. If you are not clear, please ask your manager.

Unit-related Syntax
-------------------

Units to be applied in Qref run should be defined under the ``units`` section.
If not defined, the default units will be considered:

.. code-block:: yaml

  units:
    time_unit: ns

.. option:: time_unit="<string>"

  Specify the unit to be applied when extracting timing paths. Can be [ ``s`` | ``ms`` | ``us`` | ``ns`` | ``ps`` ]. When applied, the time unit will be enforced when running Qref and extracting timing to generate reports.

Technology-related Syntax
-------------------------

Technology-related information should be defined under the ``technology`` section

.. option:: root="<string>"

  Define the root directory of a PDK. Suggest to use absolute path when running a local test. 

.. option:: corner="<string>"

  Specify the corner to be considered for process variations. Can be 

  - ``tt``: typical-typical
  - ``tt85c``: typical-typical corner at the highest temperature required by commercial standard
  - ``bc``: best case
  - ``wc``: worst case

  .. note:: The corner names are pre-defined. It is different from the given names in PDKs. If you are not clear, please ask your manager.

.. option:: pvt="<string>"

  The process-voltage-temperature corner. 

.. option:: rc="<string>"

  The corner for metal RC paraistics.

.. option:: ocv="<string>"

  The corner for on-chip variations.

.. _file_format_task_file_netlist_section:

Netlist-related Syntax
----------------------

Netlist-related information should be defined under the ``netlist`` section
The netlists are modeling the eFPGA fabric that are going to be analyzed

.. option:: root="<string>"

  Define the root directory of netlists where all the netlists (``.v`` or ``.v.gz``) are placed. Suggest to use absolute path when running a local test. 

  .. note:: Reserved word ``[netlist_type]`` can be applied here. Once defined, the content will be replaced by the type of netlist (defined through ``type``)

.. option:: type="<string>"

  The type of the netlists, representing their abstract-level. Can be

  - ``rtl``: register-transfer-level
  - ``gl``: gate-level
  - ``pl``: post-layout

.. note:: The netlist type can be overwritten through the command-line option '-ont' or '--overwrite_netlist_type'.

.. option:: on_chip_variation="<bool>"

  Specify if the on-chip variation should be considered or not. The OCV should be provided in ``.aocvm`` format.

  .. warning:: This part is broken. Please do not use!

.. option:: exclude="<string>"

  Define the list of netlist files which should **NOT** be included when synthesis. For example, some netlists which are designed for simulation only, e.g., only include other netlists, are suggested to be excluded.

.. option:: link_path="<string>"

.. note:: This is optional unless there are db files which are not included by PDK

  Define the list of database files which are required to be linked. For example, some IPs are treated as blackboxes during synthesis, which do require a timing library (.db) to be linked. For example,

.. code-block:: yaml

  link_path:
    - "../netlist/ips/bram1k.db"
    - "../netlist/ips/bram2k.db"

Parasitic-related Syntax
------------------------

Parasitic-related information should be defined under the ``rc_parasitics`` section

.. note:: The RC parasitics are only considered when using post-layout netlists

.. option:: include="<bool>"

  Specify if the RC parasitics should be considered or not. The RC parasitics should be provided in (``.spef`` or ``.spef.gz``) format. 

.. option:: root="<string>"

  Define the root directory of netlists where all the parasitic files are placed. Suggest to use absolute path when running a local test. 

