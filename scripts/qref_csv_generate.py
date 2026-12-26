import csv
import argparse


###############################################################
##1.open txt and generate level1 data list and level2 data list
###############################################################
def generate(input, output):
    with open(input, encoding="utf-8", mode="r") as f:
        datas = f.readlines()
        whole_level_list = []
        level1_list = []
        level2_list = []
        ls_split = []
        datas = datas[16:-1]
        num_index = []
        datas_remove_list = []
        for data in datas:
            # print(data)
            ls_split = data.split(" ")
            if ls_split[0] == "" and ls_split[2] != "":
                for i in ls_split:
                    if i != "":
                        whole_level_list.append(i)
                num_index.append(datas.index(data))
                level1_list.append(whole_level_list)
            else:
                for i in ls_split:
                    if i != "":
                        whole_level_list.append(i)
                level2_list.append(whole_level_list)
            datas_remove_list.append(whole_level_list)
            whole_level_list = []
        dct = {}
        for i in range(len(num_index)):
            if i == len(num_index) - 1:
                dct[level1_list[i][0]] = datas_remove_list[num_index[i] + 1 :]
            else:
                dct[level1_list[i][0]] = datas_remove_list[num_index[i] + 1 : num_index[i + 1]]

    level1_list_copy = []
    ###############################################################
    ##1.delete useless data for level1 and level2,only save Block Name, Int Power, Switch Power, Leak Power, Peak Power, Total Power
    ###############################################################
    for data in level1_list:
        data = data[:1] + data[2:6] + data[-2:-1]
        level1_list_copy.append(data)

    level2_with_Hierarchy_Inst_Name_list = []
    level2_remove_Inst_Name_list = []
    level2_type_name = []
    for key, value in dct.items():
        for k in value:
            name = key + "." + k[0]
            k[0] = name
            k = k[:1] + k[2:6] + k[-2:-1]
            level2_remove_Inst_Name_list.append(k)
    ###############################################################
    # 1.delete duplicate level2 name and get pure level2 name
    ###############################################################
    for dt in level2_list:
        level2_type_name.append(dt[1])
    level2_type_name = list(set(level2_type_name))
    ###############################################################
    # 1.according to pure level2 name,generate data list
    ###############################################################
    int_power_sum = []
    switch_power_sum = []
    leak_power_sum = []
    peak_power_sum = []
    total_power_sum = []
    sum_int = 0
    sum_switch = 0
    sum_leak = 0
    sum_peak = 0
    sum_total = 0
    for element in level2_type_name:
        for ele in level2_list:
            if element == ele[1]:
                sum_int += float(ele[2])
                sum_switch += float(ele[3])
                sum_leak += float(ele[4])
                sum_peak += float(ele[5])
                sum_total += float(ele[-2])

        int_power_sum.append(format(sum_int, ".4E"))
        switch_power_sum.append(format(sum_switch, ".4E"))
        leak_power_sum.append(format(sum_leak, ".4E"))
        peak_power_sum.append(format(sum_peak, ".4E"))
        total_power_sum.append(format(sum_total, ".4E"))
        sum_int = 0
        sum_switch = 0
        sum_leak = 0
        sum_peak = 0
        sum_total = 0
    level2_block_type = []
    for i in range(len(int_power_sum)):
        level2_block_type.append(
            [
                level2_type_name[i][1:-1],
                int_power_sum[i],
                switch_power_sum[i],
                leak_power_sum[i],
                peak_power_sum[i],
                total_power_sum[i],
            ]
        )

    with open(
        output_file + "_" + "level1_block_power_stats.csv", "a", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f)
        writer.writerow(name_list)
        for i in level1_list_copy:
            for j in range(1, len(i)):
                i[j] = format(float(i[j]), ".4E")
            writer.writerow(i)
        f.close()
    with open(
        output_file + "_" + "level2_block_power_stats.csv", "a", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f)
        writer.writerow(name_list)
        for i in level2_remove_Inst_Name_list:
            for j in range(1, len(i)):
                i[j] = format(float(i[j]), ".4E")
            writer.writerow(i)
        f.close()
    with open(
        output_file + "_" + "block_type_power_stats.csv", "a", encoding="utf-8", newline=""
    ) as f:
        writer = csv.writer(f)
        writer.writerow(name_list_block)
        for i in level2_block_type:
            writer.writerow(i)
        f.close()

    ##################################################################
    # level1_list_copy is the final data for level1
    # level2_remove_Inst_Name_list is the final data for level 2 blocks (Use Hierarchy Inst Name)
    # level2_block_type is the final data for block type (level 2, Use Module Name in Brackets)
    ##function:write to csv
    ##################################################################################


if __name__ == "__main__":
    name_list = [
        "Block Name",
        "Int Power",
        "Switch Power",
        "Leak Power",
        "Peak Power",
        "Total Power",
    ]
    name_list_block = [
        "Block Type",
        "Int Power",
        "Switch Power",
        "Leak Power",
        "Peak Power",
        "Total Power",
    ]
    parser = argparse.ArgumentParser(description="Generate csv file according to existing txt ")
    parser.add_argument(
        "--input_file",
        required=True,
        help="A txt file that need to be handled",
    )
    parser.add_argument(
        "--output_file_master_name",
        default="mx_200_px",
        help="3 csv files that have been classified",
    )
    args = parser.parse_args()
    input_path = args.input_file
    output_file = args.output_file_master_name
    generate(input_path, output_file)
