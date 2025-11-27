from collections import defaultdict
from fnmatch import translate
from abc import ABC, abstractmethod
from pyexpat import features

import pandas as pd
import math


class TableEntity(ABC):

    def __init__(self, header, values, decision, id):
        self.__features = tuple(header)
        self.__map_values = {k:v for k, v in zip(header, values)}
        self.__decision = decision
        self.__id = id


    def get_value(self, feature):
        return self.__map_values[feature]

    def decision(self):
        return self.__decision

    def get_features(self):
        return self.__features

    def get_id(self):
        return self.__id


    def __repr__(self):
        return f"TableEntity(features={self.__features}, __map_values{self.__map_values}), __decision{self.__decision}"

    def __str__(self):

        values  = [self.__map_values[feature] for feature in self.__features]

        table = ([*self.__features, "Decision"], [*values, self.__decision])
        df = pd.DataFrame(table)
        return df.to_string(index=False, header=False)

        
        


class Table:
    def __init__(self, data):
        self.__encoding_table = [[] for _ in range(len(data['table']))]
        self.__table = [list(row) for row in data['table']]
        self.__trend = data['trend']
        self.__map_values = defaultdict(dict)
        self.__coll_flag = [0 for _ in range(len(self.__table[0]))]
        self.__decisions = data['decisions']

        pd.set_option('display.max_columns', None)  # None означает "показывать все"
        pd.set_option('display.width', None)  # Убрать ограничение по ширине
        pd.set_option('display.max_colwidth', None)


    def __get_feature_values__(self,  feature_idx, table=None):
        if table is None or table == 'table':
            table = self.__table
        elif table == 'origin':
            table = self.__origin_table
        else:
            raise NotImplementedError("Wrong table name")

        feature = table[0][feature_idx]
        if self.__trend.get(feature, None) is not None:
            return self.__trend.get(feature)
        res = set()
        for row_i in range(1, len(table)):
            res.add(table[row_i][feature_idx])
        return list(res)

    def __create_massege__(self, feature, values, values_map):
        msg = list()
        msg.append(f'{feature}: ')
        for i, value in enumerate(values):
            msg.append(f'{value}={values_map[value]}')
            if i != len(values) - 1:
                msg.append(', ')
            else:
                msg.append('.')
        return "".join(msg)

    def __change___table__(self, values_map, idx):
        itr___table = iter(self.__table)
        next(itr___table)
        for row in itr___table:
            row[idx] = values_map[row[idx]]

    # Encoding methods

    def label_encoding(self, idx):

        if self.__coll_flag[idx] == 1:
            del self.__map_value[self.__table[0][idx]]

        # create map
        values = self.__get_feature_values__(idx)
        values_map = dict()
        for i, value in enumerate(values):
            values_map[value] = i

        
        # add to global map
        self.__map_values[self.__table[0][idx]] = values_map

        # add to column
        itr_table = iter(self.__table)
        feature = next(itr_table)[idx]
        self.__encoding_table[0].append(feature)
        for i, row in enumerate(itr_table, start=1):
            value = row[idx]
            digit_value = self.__map_values[feature][value]
            self.__encoding_table[i].append(digit_value)



        # return message
        header = self.__table[0]
        self.__coll_flag[idx] = 1
        return self.__create_massege__(header[idx], values, values_map)


    def binary_encoding(self, idx):
        # validation
        values = self.__get_feature_values__(idx)
        if len(values) != 2:
            raise "Binary encoding error: This method only works for binary data"

        if self.__coll_flag[idx] == 1:
            del self.__map_value[self.__table[0][idx]]

        # create map
        values_map = dict()
        values_map[values[0]] = 0
        values_map[values[1]] = 1

        # add to global map
        self.__map_values[self.__table[0][idx]] = values_map

        # add column to encoding table
        itr_table = iter(self.__table)
        feature = next(itr_table)[idx]
        self.__encoding_table[0].append(feature)
        for i, row in enumerate(itr_table, start=1):
            value = row[idx]
            digit_value = self.__map_values[feature][value]
            self.__encoding_table[i].append(digit_value)

        # return message
        header = self.__table[0]
        self.__coll_flag[idx] = 1
        return self.__create_massege__(header[idx], values, values_map)


    def one_hot_encoding(self, idx):
        if self.__coll_flag[idx] == 1:
            del self.__map_value[self.__table[0][idx]]

        # creating map
        values_map = defaultdict(dict)
        values = self.__get_feature_values__(idx)
        for cur_value in values:
            new_feature = f'{self.__table[0][idx]}_{cur_value}'
            values_map[new_feature] = {value: int(value == cur_value) for value in values}

        # add to global map
        self.__map_values.update(values_map)

        # add to column
        for value in values:
            itr_table = iter(self.__table)
            new_feature = f'{next(itr_table)[idx]}_{value}'
            self.__encoding_table[0].append(new_feature)
            for i, row in enumerate(itr_table, start=1):
                value_cell = row[idx]
                digit_value = self.__map_values[new_feature][value_cell]
                self.__encoding_table[i].append(digit_value)

        # return message
        self.__coll_flag[idx] = 1
        msg = list()
        for feature in values_map.keys():
            msg.append(self.__create_massege__(feature, values, values_map[feature]))
        return '\n'.join(msg)

    # def target_encoding(self, idx1, idx2):
    #     # группировка по значению столбца idx1 , а в idx2 результат агрегатной функции (среднее значение)
    #     # idx1 - целевой признак
    #     # ind2 - кол-ый признак
    #
    #     # creating map
    #     values1 = self.__get_feature_values__(idx1, __table='origin')
    #     values_map  = dict()
    #     for i in range(1, len(self.__table)):
    #         if  values_map.get(self.__origin___table[i][idx1], None) is None:
    #             # [ total, amount ]
    #             values_map[self.__origin___table[i][idx1]] = [0, 0]
    #
    #         values_map[self.__origin___table[i][idx1]][0] += self.__table[i][idx2]
    #         values_map[self.__origin___table[i][idx1]][1] += 1
    #
    #     for k, v in values_map.items():
    #         values_map[k] =  round(values_map[k][0] / values_map[k][1], 3)
    #
    #     # add to global map
    #     self.__map_values[self.__table[0]] = values_map
    #
    #     # return msg
    #     header = self.__table[0]
    #     return self.__create_massege__(header[idx1], values1, values_map)

    def ordinary_encoding(self, idx):
        if self.__trend.get(self.__table[0][idx], None) is None:
            raise "Ordinary encoding error: This method only works for ordinary data"
        return self.label_encoding(idx)



    def cycle_encoding(self, idx):
        if self.__coll_flag[idx] == 1:
            del self.__map_value[self.__table[0][idx]]
        # create map
        values = self.__get_feature_values__(idx)
        values_map = dict()
        for i, value in enumerate(values):
            x = round(math.cos(2 * math.pi * (i - 1) / len(values)), 3)
            y = round(math.sin(2 * math.pi * (i - 1) / len(values)), 3)
            values_map[value] = Vector2D(x, y)

        # add to global map
        self.__map_values[self.__table[0][idx]] = values_map

        # add column to encoding table
        itr_table = iter(self.__table)
        feature = next(itr_table)[idx]
        self.__encoding_table[0].append(feature)
        for i, row in enumerate(itr_table, start=1):
            value = row[idx]
            digit_value = self.__map_values[feature][value]
            self.__encoding_table[i].append(digit_value)

        # return message
        header = self.__table[0]
        self.__coll_flag[idx] = 1
        return self.__create_massege__(header[idx], values, values_map)

    def nothing_encoding(self, idx):

        # create map
        values = self.__get_feature_values__(idx)
        values_map = dict()
        for i, value in enumerate(values):
            values_map[value] = value

        # add to global map
        self.__map_values[self.__table[0][idx]] = values_map

        # add column to encoding table
        itr_table = iter(self.__table)
        feature = next(itr_table)[idx]
        self.__encoding_table[0].append(feature)
        for i, row in enumerate(itr_table, start=1):
            value = row[idx]
            digit_value = self.__map_values[feature][value]
            self.__encoding_table[i].append(digit_value)

        # return message
        header = self.__table[0]
        self.__coll_flag[idx] = 1
        return self.__create_massege__(header[idx], values, values_map)


    def to_str_origin(self):
        extended_table = [[*row, self.__decisions[i - 1]] if i != 0 else [*row, 'Decision'] for i, row in enumerate(self.__table)]
        df = pd.DataFrame(extended_table)
        return df.to_string(index=True, header=False)

    def to_str_encoding_table(self):
        extended_table = [[*row, self.__decisions[i - 1]] if i != 0 else [*row, 'Decision'] for i, row in enumerate(self.__encoding_table)]
        df = pd.DataFrame(extended_table)
        return df.to_string(index=True, header=False)



    def get_entities(self):
        if not all(self.__coll_flag):
            return None
        list_entities = list()
        itr_table = iter(self.__encoding_table)
        header = next(itr_table)
        for i, row in enumerate(itr_table):
            entity = TableEntity(header, row, self.__decisions[i], i + 1)
            list_entities.append(entity)
        return list_entities


class Vector2D:
    def __init__(self, x, y):
        self.__x = x
        self.__y = y

    def get_x(self):
        return self.__x

    def get_y(self):
        return self.__y

    def get_angle(self):
        angle = math.atan2(self.__y, self.__x)
        return angle if angle >= 0 else angle + 2 * math.pi

    @classmethod
    def from_angle(cls, angle):
        """Создает вектор из угла"""
        return cls(math.cos(angle), math.sin(angle))

    def circular_mean(self, other):
        if isinstance(other, Vector2D):
            # Средний угол
            angle1 = self.get_angle()
            angle2 = other.get_angle()

            # Учитываем циклическую природу углов
            if abs(angle1 - angle2) > math.pi:
                if angle1 < angle2:
                    angle1 += 2 * math.pi
                else:
                    angle2 += 2 * math.pi

            mean_angle = (angle1 + angle2) / 2
            if mean_angle >= 2 * math.pi:
                mean_angle -= 2 * math.pi

            return Vector2D.from_angle(mean_angle)
        else:
            raise NotImplementedError

    def __hash__(self):
        return hash((round(self.__x, 10), round(self.__y, 10)))

    def __add__(self, other):
        if isinstance(other, Vector2D):
            return Vector2D(self.__x + other.get_x(), self.__y + other.get_y())
        else:
            raise NotImplementedError

    def __truediv__(self, scalar):
        if isinstance(scalar, int | float):
            return Vector2D(self.__x / scalar, self.__y / scalar)
        else:
            raise NotImplementedError

    def __lt__(self, other):
        if isinstance(other, Vector2D):
            return self.get_angle() < other.get_angle()
        return NotImplemented

    def __le__(self, other):
        if isinstance(other, Vector2D):
            return self.get_angle() <= other.get_angle()
        return NotImplemented

    def __gt__(self, other):
        if isinstance(other, Vector2D):
            return self.get_angle() > other.get_angle()
        return NotImplemented

    def __ge__(self, other):
        if isinstance(other, Vector2D):
            return self.get_angle() >= other.get_angle()
        return NotImplemented

    def __eq__(self, other):
        if isinstance(other, Vector2D):
            return math.isclose(self.get_angle(), other.get_angle())
        return NotImplemented

    def __repr__(self):
        return f"Vector2D(x={self.__x}, y={self.__y})"


    def __str__(self):
        return f"({self.__x}, {self.__y})"







