.. _file_format_pdk_config_file:

PDK Config File (.xml)
======================

The pdk config file contains detailed PDK-related information which can be used in a STA task (See details in :ref:`file_format_task_file`)

.. literalinclude:: example_pdk_config.xml
  :language: yaml

General Syntax
--------------

.. option:: root="<string>"

  Specify the root path for the installed PDK. Will apply to each standard cell library file. The final root path will include the ``pdk_root`` defined in the STA task file

Standard Cell Library
---------------------

All the standard cell libraries should be defined under node ``sclibs``.

.. option:: name="<string>"

  Specify the unique name for the standard cell library, which synthesis tasks can specify as the reference and target libraries.

.. option:: tag="<string>"

  Specify the alias of the standard cell library file, representing the **Process, Voltage and Temperature** (PVT) corner. The PVT alias will be selected in STA tasks.

Corner Map
----------

Define the mapping between the corner name (user can select from task configuration file) and 

- the corner of standard cell libraries (*.lib or *.db)
- the corner of RC parasitic file (*.spef)

.. code-block:: xml

   <corner_map>
     <corner name="tt_025C_1v80">
       <sclib>tt_025C_1v80</sclib>
       <rc>cn_25c</rc>
     </corner>
   </corner_map>

.. option:: <corner name="string"/>

  Specify the user-defined corner name which user can select from task configuration file using syntax ``corner`` under the technology section

.. option:: <sclib>"string"</sclib>

  Specify the corner name of a standard cell library which should be associated to the user-defined corner name. Must be a valid corner under the syntax ``tag`` of the standard cell definition

.. option:: <rc>"string"</rc>

  Specify the corner name of a RC parasitics which should be associated to the user-defined corner name. Must be a valid corner under the syntax ``tag`` of the RC parasitic section

Design Constants
----------------

Define the constants for the benchmark-related analysis.
This is mainly used to annotate signal activity from waveform files to the STA engine.
In the waveform file, the path of each signal includes the top-level module name and the DUT module, which is visible to eFPGA netlists.

.. code-block:: xml

  <design>
    <testbench_module_postfix>_top_formal_verification</testbench_module_postfix>
    <dut_module_postfix>U0_formal_verification</dut_module_postfix>
  </design

.. option:: testbench_module_postfix="string"

  Define the postfix of the top-level module name in waveform files. The example above shows the postfix used by the OpenFPGA.

.. option:: dut_module_postfix="string"

  Define the postfix of the *Design-Under-Test* (DUT) module name in waveform files. The example above shows the postfix used by the OpenFPGA.

  

