import itertools
import typing
from abc import ABC, abstractmethod
from collections import Counter
from graphviz import Digraph
from table import TableEntity, Vector2D


class SplitPoint:
    def __init__(self, feature, value):
        self.__feature = feature
        self.__value = value
    def get_value(self):
        return self.__value
    def get_feature(self):
        return self.__feature

    def func(self, table_entity) -> bool:
        return table_entity.get_value(self.__feature) < self.__value

    def __str__(self):
        return f"SplitPoint({self.__feature}, {self.__value})"
    def __repr__(self):
        return f"SplitPoint({self.__feature}, {self.__value})"

class Node(ABC):

    @abstractmethod
    def evaluate(self, table_entity: TableEntity):
        pass

    @abstractmethod
    def __repr__(self) -> str:
        pass

class FactorNode(Node):
    def __init__(self):
        self.sp = None
        self.nodes = []
    
    def set_split_point(self, sp: SplitPoint):
        self.sp = sp

    def __predicate__(self, table_entity) -> bool:
        return self.sp.func(table_entity)

    def add(self, node: Node):
        if len(self.nodes) >= 2:
            raise IndexError
        self.nodes.append(node)



    def get_left(self):
        return self.nodes[0]
    def get_right(self):
        return self.nodes[1]

    def evaluate(self):
        pass

    def __repr__(self) -> str:
        return f"FactorNode(predicate= {self.sp.get_feature()}<{self.sp.get_value()})"

class TerminalNode(Node):
    def __init__(self, decision, tmp):
        self.decision = decision
        self.tmp = tmp

    def get_decision(self):
        return self.decision
    def evaluate(self):
        pass
    def __repr__(self) -> str:
        return f"\nTerminalNode(decision={self.decision}) {self.tmp}"


class DecisionTree:

    def __init__(self, rows, max_depth=100, min_amount=100):
        if len(rows) < min_amount:
            print(len(rows))
            raise ValueError

        self.nodes = []
        self.max_depth = max_depth

        queue = [(rows, 0, 0)]
        while len(queue) > 0:
            # get cur container and node
            container, node_idx, depth = queue.pop(0)
            if depth > self.max_depth:
                # return
                raise ValueError

            # get Terminal node which connected with this container
            try:
                node = self.nodes[node_idx]
            except IndexError:
                node = FactorNode()
                self.nodes.append(node)


            # get split point

            sp = self.__create_split_point__(container)

           # set this split point to Terminal node
            node.set_split_point(sp)

            # divide by two groups
            container1 = []
            container2 = []
            for row in container:
                if sp.func(row):
                    container1.append(row)
                else:
                    container2.append(row)


            # check both groups
            for container_i in (container1, container2):
                if self.__is_clear__(container_i):
                    # create Terminal node
                    decision = container_i[0].decision()
                    next_node = TerminalNode(decision, [row.get_id() for row in container_i])
                    node.add(next_node)
                    self.nodes.append(next_node)
                else:
                    # create Factor node
                    next_node = FactorNode()
                    node.add(next_node)
                    self.nodes.append(next_node)
                    queue.append((container_i, len(self.nodes) - 1, depth + 1))




    def print_nodes(self):
        print(self.nodes)

    def __is_clear__(self, container):
        decision_amount = set(entity.decision() for entity in container)
        return len(decision_amount) == 1

    def __mean__(self, a, b):
        if isinstance(a, Vector2D) and isinstance(b, Vector2D):
            c = a.circular_mean(b)
        else:
            c = (a + b) / 2
        return c


    def __create_split_point__(self, rows):
        sp_list = []
        features = rows[0].get_features()
        for feature in features:
            values = sorted(set(row.get_value(feature) for row in rows))
            for i in range(1, len(values)):
                split_value = self.__mean__(values[i], values[i - 1])
                # split_value = (values[i - 1]  + values[i]) / 2
                split_point = SplitPoint(feature, split_value)
                gini = self.__gini__(rows, split_point)
                sp_list.append((split_point, gini))
        # [print(el) for el in sp_list]

        # choose the best split_point by lowest gini
        if sp_list:
            min_gini = min(sp_list, key=lambda x: x[1])
        else:
            pass
        return min_gini[0]


    def __gini__(self, rows, split_point) -> float:

        total_decisions_count = set(row.decision() for row in rows)
        container1 = []
        container2 = []
        for row in rows:
            if split_point.func(row):
                container1.append(row)
            else:
                container2.append(row)
        len1 = len(container1)
        len2 = len(container2)
        decisions1 = Counter(row.decision() for row in container1)
        decisions2 = Counter(row.decision() for row in container2)

        # print(f"Group 1: {len1} elements, {decisions1}")
        # print(f"Group 2: {len2} elements, {decisions2}")
        # print(end='\n\n')

        gini1 = 1
        for decision in total_decisions_count:
            # вероятность каждого решения для первой группы в квадрате
            gini1 -= (decisions1.get(decision, 0) / len1)**2

        gini2 = 1
        for decision in total_decisions_count:
            # вероятность каждого решения для первой группы в квадрате
            gini2 -= (decisions2.get(decision, 0) / len2) ** 2

        # print(gini1, gini2)

        # средневзвешенная сумма частот
        gini = gini1 * len1/len(rows) + gini2 * len2/len(rows)

        return gini


def visualize_tree(tree: DecisionTree, filename='./data/decision_tree'):
    dot = Digraph(comment='Decision Tree')
    dot.attr('node', shape='ellipse')

    visited = set()  # Чтобы избежать повторного посещения узлов

    def add_nodes(node_idx, parent_name=None, edge_label=""):
        if node_idx in visited or node_idx >= len(tree.nodes):
            return
        visited.add(node_idx)

        node = tree.nodes[node_idx]
        node_name = f"node_{node_idx}"

        if isinstance(node, TerminalNode):
            # Терминальный узел
            label = f"Decision: {node.decision}\nSamples: {node.tmp}"
            dot.node(node_name, label, shape='box', style='filled', color='lightgreen')
        else:
            # Факторный узел
            if node.sp:
                label = f"{node.sp.get_feature()} < {node.sp.get_value():.2f}"
            else:
                label = "No split point"
            dot.node(node_name, label, shape='ellipse', style='filled', color='lightblue')

            # Добавляем дочерние узлы
            for i, child_node in enumerate(node.nodes):
                if child_node in tree.nodes:
                    child_idx = tree.nodes.index(child_node)
                    edge_label = "True" if i == 0 else "False"
                    add_nodes(child_idx, node_name, edge_label)

        # Добавляем связь с родителем
        if parent_name:
            dot.edge(parent_name, node_name, label=edge_label)

    # Начинаем с корневого узла
    if tree.nodes:
        add_nodes(0)
    else:
        print("Tree is empty!")

    dot.render(filename, view=True, format='png')
    print(f"Tree visualization saved as {filename}.png")
    return dot