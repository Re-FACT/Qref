import time
import logging
import yaml
import os
import re
import subprocess
from datetime import timedelta
from datetime import datetime
from xml.dom import minidom
import gzip

# Constants


# Class of a QREF sdc generator
class QrefSdcManager:
    def __init__(self):
        # Internal data
        self.__device_name_ = ""
        self.__device_version_ = ""
        self.__input_bitstream_base_ = ""
        self.__input_bitstream_value_ = ""
        self.__output_sdc_ = ""

        # Internal data
        self.__data_ = {}
        # Constants
        self.__ID_TAG_ = "id"
        self.__PATH_TAG_ = "path"
        self.__VALUE_TAG_ = "value"
        self.__DEFAULT_VALUE_ = "0"
        self.__GZIP_FILE_POSTFIX_ = ".gz"

    # Set the device name to run the QREF job
    def set_device_name(self, val):
        self.__device_name_ = val

    # Set the device version to run the QREF job
    def set_device_version(self, val):
        self.__device_version_ = val

    # Set the runtime directory to execute QREF job
    def set_input_bitstream_base_file(self, val):
        self.__input_bitstream_base_ = val

    # Set the runtime directory to execute QREF job
    def set_input_bitstream_value_file(self, val):
        self.__input_bitstream_value_ = val

    # Set the runtime directory to execute QREF job
    def set_output_sdc_file(self, val):
        self.__output_sdc_ = val

    # Load paths from a file
    def __load_paths(self, path_file):
        if path_file.endswith(self.__GZIP_FILE_POSTFIX_):
            with gzip.open(path_file, "rb") as f:
                xml_content = f.read().decode("utf-8")
                path_xml = minidom.parseString(xml_content)
        else:
            path_xml = minidom.parse(path_file)
        config_bits = path_xml.getElementsByTagName("bit")
        for config_bit in config_bits:
            config_bit_id = config_bit.attributes[self.__ID_TAG_].value
            self.__data_[config_bit_id] = [
                config_bit.attributes[self.__PATH_TAG_].value,
                self.__DEFAULT_VALUE_,
            ]

    def __load_values(self, bit_file):
        if bit_file.endswith(self.__GZIP_FILE_POSTFIX_):
            with gzip.open(bit_file, "rb") as f:
                xml_content = f.read().decode("utf-8")
                value_xml = minidom.parseString(xml_content)
        else:
            value_xml = minidom.parse(bit_file)
        config_bits = value_xml.getElementsByTagName("bit")
        for config_bit in config_bits:
            config_bit_id = config_bit.attributes[self.__ID_TAG_].value
            if config_bit_id not in self.__data_:
                logging.error(
                    f"Bit id '{config_bit_id}' defined in bitstream value file does not exist in bitstream path file! Please double check\n"
                )
                self.__error_count_ += 1

            self.__data_[config_bit_id][1] = config_bit.attributes[self.__VALUE_TAG_].value

    def __bit_ids(self):
        return list(self.__data_.keys())

    def __path(self, bit_id):
        if not bit_id in self.__data_:
            raise Exception(f"Bit id '{bit_id}' does not exist!\n")
        return self.__data_[bit_id][0]

    def __value(self, bit_id):
        if not bit_id in self.__data_:
            raise Exception(f"Bit id '{bit_id}' does not exist!\n")
        return self.__data_[bit_id][1]

    # Run a bitstream-to-sdc job
    def run_bitstream2sdc(self):
        # Log runtime
        full_flow_start_time = time.time()
        logging.info(f"Running bitstream-to-sdc generation...")

        self.__error_count_ = 0

        # Log runtime
        start_time = time.time()
        logging.info(f"Loading bitstream paths from '{self.__input_bitstream_base_}' ...")
        self.__load_paths(self.__input_bitstream_base_)
        end_time = time.time()
        time_diff = timedelta(seconds=(end_time - start_time))
        time_str = "Loading bitstream paths took " + str(time_diff)
        logging.info(time_str)
        if self.__error_count_:
            time_str = f"Loading bitstream paths failed with {self.__error_count_} errors"
        else:
            time_str = f"Loading bitstream paths succeed"
        logging.info(time_str)
        if self.__error_count_:
            return self.__error_count_

        start_time = time.time()
        logging.info(f"Loading bitstream values from '{self.__input_bitstream_value_}' ...")
        self.__load_values(self.__input_bitstream_value_)
        end_time = time.time()
        time_diff = timedelta(seconds=(end_time - start_time))
        time_str = "Loading bitstream values took " + str(time_diff)
        logging.info(time_str)
        if self.__error_count_:
            time_str = f"Loading bitstream values failed with {self.__error_count_} errors"
        else:
            time_str = f"Loading bitstream values succeed"
        logging.info(time_str)
        if self.__error_count_:
            return self.__error_count_

        logging.info("Writing SDC file " + str(self.__output_sdc_) + "...")

        # Create directories if does not exist
        os.makedirs(os.path.dirname(self.__output_sdc_), exist_ok=True)
        with open(self.__output_sdc_, "w") as o_sdc_file:
            # write a head
            o_sdc_file.write("# Generated SDC file\n")
            now = datetime.now()
            o_sdc_file.write(
                "######################################################################\n"
            )
            o_sdc_file.write("# Time Stamp: " + str(now.strftime("%d/%m/%Y %H:%M:%S")) + "\n")
            o_sdc_file.write("# Total SDC paths: " + str(len(self.__bit_ids())) + "\n")
            o_sdc_file.write(
                "# !!! THIS FILE IS AUTOMATICALLY GENERATED. PLEASE DO NOT MODIFY IT!!!\n"
            )
            o_sdc_file.write(
                "######################################################################\n"
            )
            # write path in each line
            for bit_id in self.__bit_ids():
                config_bit_path = self.__path(bit_id)
                # Convert the path into SDC format
                config_bit_path_vec = config_bit_path.split(".")
                sdc_bit_path = "/".join(config_bit_path_vec[1:])
                sdc_line = (
                    str("set_case_analysis ")
                    + str(self.__value(bit_id))
                    + str(" ")
                    + str(sdc_bit_path)
                )
                o_sdc_file.write(sdc_line + str("\n"))

        end_time = time.time()
        time_diff = timedelta(seconds=(end_time - start_time))

        time_str = "Writing SDC took " + str(time_diff)
        logging.info(time_str)

        full_flow_end_time = time.time()
        time_diff = timedelta(seconds=(full_flow_end_time - full_flow_start_time))

        time_str = "Bitstream-to-sdc took " + str(time_diff)
        logging.info(time_str)

        return self.__error_count_

    # Check if run is successful
    def num_error(self):
        return self.__error_count_

    # Clear all the data
    def clear(self):
        self.__init__()
