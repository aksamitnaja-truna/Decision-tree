from loader import Loader
import table
import decision_tree




def create_table():
    return table.Table(Loader.load_from_json('./data/table3.json'))

def encoding(lv_table):
    # create message list (encoding rule)
    msg_list = list()

    # encoding columns
    msg_list.append(lv_table.one_hot_encoding(0))
    msg_list.append(lv_table.nothing_encoding(1))
    msg_list.append(lv_table.nothing_encoding(2))
    msg_list.append(lv_table.nothing_encoding(3))

    # print messages and table
    str_table = lv_table.to_str_origin() + f'\n{"_" * 500}\n'
    messages = "\n".join([msg for msg in msg_list])
    str_changed_table = lv_table.to_str_encoding_table()

    output = "\n\n".join([str_table, messages, str_changed_table])
    Loader.str_to_txt(output, file_path='./data/output.txt')

def create_tree(table, max_depth, min_amount):
    return decision_tree.DecisionTree(table.get_entities(), max_depth=max_depth, min_amount=min_amount)






if __name__ == '__main__':

    # 1. creating table. read table from the json file
    table = create_table()
    # 2. encoding values. From human-readable to computer-readable(digit format)
    encoding(table)
    # 3. creating DecisionTree
    tree = create_tree(table, max_depth=3, min_amount=10)
    # visualize
    decision_tree.visualize_tree(tree)


    tree.print_nodes()









