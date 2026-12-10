

from collections.abc import Sequence
from typing import NamedTuple

# must come after base test import
import const_keys as keys
import util
from __builtins__ import East, Entities, North, South, West, string

from .base_test import *


def _red(text: string) ->string:
    return f"\033[91m{text}\033[0m"

def _yellow(text: string) -> string:
    return f"\033[93m{text}\033[0m"

def _debug_areas(areas: list[dict[string, tuple[tuple[int, int], tuple[int, int]]]]) ->string:
    world_x = int(max([a[keys.TOP_RIGHT][0] for a in areas]))
    world_y = int(max([a[keys.TOP_RIGHT][1] for a in areas]))
    col_dict = {}
    for area in areas:
        for col in range(int(area[keys.BOT_LEFT][0]), int(area[keys.TOP_RIGHT][0] + 1)):
            if col in col_dict and area[keys.ITEM] in col_dict[col]:
                col_dict[col].append(area[keys.ITEM])
                continue
            col_dict[col] = [area[keys.ITEM]]
    col = "".join(
        str(col_dict.get(c, ['~'])[0]) 
        if len(col_dict[c]) == 1 
        else _red(str(sum(col_dict[c])))
        for c in range(world_x)
    )
    res = f"{world_x} x {world_y} grid\n"
    res += "\n".join(col for _ in range(world_x))
    return res
            


class ObservedCase(NamedTuple):
    weights: Sequence[float]
    area: tuple[int, int]
    expected: list[dict[string, tuple[float, float] | float]]

class TestFindAreas(BaseCase):
    def test_simple(self):
        self._set_map_size(4)
        goal_weights = {
            Entities.Pumpkin: 1,
            Entities.Bush: 1,
        }
        weights_list = [1, 1]
        res = util.find_areas(weights_list, (4, 4))
        self.assertEqual(res, [
            {
                keys.BOT_LEFT: (0, 0),
                keys.TOP_RIGHT: (1.0, 3),
                'item': 0,
                "divided": 1
            },
            {
                keys.BOT_LEFT: (2, 0),
                keys.TOP_RIGHT: (3.0, 3),
                'item': 1,
                "divided": 1
            }
        ])

    def test_gt_2(self):
        self._set_map_size(9)

        goal_weights = {
            Entities.Pumpkin: 1,
            Entities.Sunflower: 1,
            Entities.Cactus: 1,
        }
        weights = [1, 1, 1]
        with self.subTest("Split on X"), mock.patch('util.random', return_value=0.1):
            res = util.find_areas(weights, (9,9))
            self.assertEqual(len(res), 3)
            self.assertEqual(res, [
                {
                    keys.BOT_LEFT: (0, 0),
                    keys.TOP_RIGHT: (2.0, 8),
                    'item': 0,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (3, 0),
                    keys.TOP_RIGHT: (5.0, 8),
                    'item': 1,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (6, 0),
                    keys.TOP_RIGHT: (8.0, 8),
                    'item': 2,
                    "divided": 1
                }
            ])

        with self.subTest("Split on Y"), mock.patch('util.random', return_value=0.9):
            res = util.find_areas(weights, (10, 10))
            self.assertEqual(len(res), 3)
            self.assertEqual(res, [
                {
                    keys.BOT_LEFT: (0, 0),
                    keys.TOP_RIGHT: (9, 3),
                    'item': 0,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (0, 4),
                    keys.TOP_RIGHT: (9, 6),
                    'item': 1,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (0, 7),
                    keys.TOP_RIGHT: (9, 9),
                    'item': 2,
                    "divided": 1
                }
            ])

    def test_gt_2_remainder(self):
        self._set_map_size(10)

        goal_weights = {
            Entities.Pumpkin: 1,
            Entities.Sunflower: 1,
            Entities.Cactus: 1,
        }
        weights = [1, 1, 1]
        with self.subTest("Split on X"), mock.patch('util.random', return_value=0.1):
            res = util.find_areas(weights, (10, 10))
            self.assertEqual(len(res), 3)
            self.assertEqual(res, [
                {
                    keys.BOT_LEFT: (0.0, 0),
                    keys.TOP_RIGHT: (3.0, 9),
                    'item': 0,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (4, 0),
                    keys.TOP_RIGHT: (6, 9),
                    'item': 1,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (7, 0),
                    keys.TOP_RIGHT: (9, 9),
                    'item': 2,
                    "divided": 1
                }
            ])

        with self.subTest("Split on Y"), mock.patch('util.random', return_value=0.9):
            res = util.find_areas(weights, (10, 10))
            self.assertEqual(len(res), 3)
            self.assertEqual(res, [
                {
                    keys.BOT_LEFT: (0, 0),
                    keys.TOP_RIGHT: (9, 3),
                    'item': 0,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (0, 4),
                    keys.TOP_RIGHT: (9, 6),
                    'item': 1,
                    "divided": 1
                },
                {
                    keys.BOT_LEFT: (0, 7),
                    keys.TOP_RIGHT: (9, 9),
                    'item': 2,
                    "divided": 1
                }
            ])

    def test_observed_cases(self):
        cases = [
            ObservedCase([0.85, 0.15],
            (12, 12),
            [
                {keys.BOT_LEFT: (0, 0), keys.TOP_RIGHT: (1, 11), keys.ITEM: 0, keys.DIVIDED: 1},
                {keys.BOT_LEFT: (2,0), keys.TOP_RIGHT: (11, 11), keys.ITEM: 1, keys.DIVIDED: 1},
            ]
        )
        ]
        for case in cases:
            # enforce always split on x
            with self.subTest(case=case), mock.patch('util.random', return_value=0.1):
                res = util.find_areas(case.weights, case.area)
                LOGGER.debug(f"Expected areas:\n{_debug_areas(case.expected)}")
                LOGGER.debug(f"Result areas:\n{_debug_areas(res)}")
                # _debug_areas(res)
                self.assertEqual(case.expected, res) 


class TestRelativePointsAndMotion(BaseCase):
    def test_point_at_direction(self):
        self._set_map_size(3)
        for direction, expected  in [
            (North, (1, 2)), (South, (1, 0)), (East, (2, 1)), (West, (0, 1))
        ]:
            with self.subTest(f"Checking {direction}", direction=direction, expected=expected):
                self._set_pos((1, 1, 0))
                res = util.point_at_direction(direction)
                self.assertEqual(expected, res)
