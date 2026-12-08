
import const_keys

keys = const_keys
from __builtins__ import (
    Any,
    Callable,
    Collection,
    Direction,
    East,
    Entities,
    Entity,
    Grounds,
    Item,
    Literal,
    North,
    Sequence,
    South,
    West,
    _int,
    get_pos_x,
    get_pos_y,
    get_world_size,
    num_items,
    quick_print,
    random,
    string,
)
from const import ENT_RENDER, ENTITIES, ITEMS
from const_keys import X, Y
from stdlib_patch import (
    enumerate,
    floor,
    index,
    lcomp,
    lcomp_const,
    lcomp_obj_key,
    sum,
    zip,
)


def reverse(to_reverse: list | tuple) -> list:
    reversed = []
    for i in range(len(to_reverse)-1, -1, -1):
        reversed.append(to_reverse[i])
    return reversed

def bubble_sort[T, R](to_sort: Collection[T], key: Callable[[T], Any] | None =None):
    vals_to_sort = list(to_sort)
    n = len(vals_to_sort)
    if key == None:
        def key(val):
            return val
    for i in range(n):
        swapped = False
        
        # Last i elements are already in place, so we don't need to check them
        for j in range(n - i - 1):
            # Traverse the array from 0 to n-i-1
            # Swap if not yet sorted
            if key(vals_to_sort[j]) > key(vals_to_sort[j + 1]):
                vals_to_sort[j], vals_to_sort[j + 1] = vals_to_sort[j + 1], vals_to_sort[j]
                swapped = True
                
        # If no two elements were swapped by inner loop, then break
        if not swapped:
            break
    return vals_to_sort


def union(a, other, others=None):
    new = set()
    here_others = [other]
    if others:
        here_others += others
    union_update(new, a, here_others)
    return new

def multiunion(sets) -> set[Any]:
    return union([], [], sets)

def union_update(a, other, others=None):
    for item in other:
        a.add(item)
    if others:
        for additional_other in others:
            for item in additional_other:
                a.add(item)




def all(to_check) -> bool:
    for item in to_check:
        if not item:
            return False
    return True

def any(to_check) -> bool:
    for item in to_check:
        if item:
            return True
    return False


def update(da: dict, db: dict) -> None:
    for key in db:
        da[key] = db[key]

def item_to_entities(item: Item) -> set[Entity]:
    return ITEMS[item]

def entity_to_item(entity: Entity) -> Item:
    return ENTITIES[entity]

def resolve_entities(e_or_i: Item | Entity) -> set[Entity]:
    if e_or_i in ITEMS:
        return ITEMS[e_or_i]
    return set([e_or_i])

def resolve_x(x) -> _int:
    if x == None:
        return get_pos_x()
    return x

def resolve_y(y) -> _int:
    if y == None:
        return get_pos_y()
    return y

REMAINING = 1
ALLOCATED = 2
TOTAL = 3

def first_sort_key(item: list | tuple) -> Any:
    return item[0]

def _all_one_el(buckets: list[dict[string, _int | list[Any]]]):

    for bucket in buckets:
        if len(bucket[keys.ELEMENTS]) != 1:
            return False

    return len(buckets) > 0

def _distribute_lcomp_handler(i):
    return {"size": 0, "i": i, keys.ELEMENTS: []}

def distribute_greedy(vals: list[tuple[_int, Any]], buckets: list[float|_int]) -> list[dict[string, Any]]:
    bucket_count = len(buckets)
    if bucket_count < 1:
        # invalid input, raise an error
        return [[(5/0, None)]]
    res_buckets: list[dict[string, _int | list[Any]]] = lcomp(
        _distribute_lcomp_handler, range(min(bucket_count, len(vals))))
    if len(vals) <= bucket_count:
        for i in range(len(vals)):
            size, item = vals[i]
            res_buckets[i] = {"size":size,"i": i,keys.ELEMENTS: [item]}
        return res_buckets
    buckets_sum = sum(buckets)
    sums = lcomp_const(0, range(bucket_count))
    # ToDo see if i need to keep this or I can just pop from this
    def sbi_key(handler_val: tuple[_int, Any]):
        return handler_val[1]
    sorted_bucket_indices = lcomp_obj_key(
        0, bubble_sort(enumerate(buckets), sbi_key))
    at_zero = list(sorted_bucket_indices)

    for size, item in reverse(bubble_sort(vals, first_sort_key)):
        if at_zero:
            idx = at_zero.pop(0)
            res_buckets[idx] = {keys.SIZE:size,"i": idx,keys.ELEMENTS: [item]}
            sums[idx] = size * buckets[idx] / buckets_sum
            continue
        min_idx = index(sums, min(sums))
        res_buckets[min_idx][keys.ELEMENTS].append(item)
        res_buckets[min_idx]["size"] += size
        sums[min_idx] += size * buckets[min_idx] / buckets_sum
        
    return res_buckets

def random_choice(items: list[Any], weights: list[float] | None = None, abnormal_tolerance=0.1) -> Any:
    # force to a list
    items = list(items)
    if weights == None:
        weights = []
        for _ in range(len(items)):
            weights.append(1.0/len(items))
    cutoffs = []
    for weight in weights:
        cutoffs.append(sum(cutoffs) + weight)
    imbalance = abs(sum(weights) - 1.0)
    if imbalance > abnormal_tolerance:
        _weights = weights
        weights = []
        for weight in _weights:
            weights.append(weight *(1-imbalance))
    cursor = 0.0
    chosen = random()
    for i in range(len(items)):
        if cutoffs[i] >= chosen:
            return items[i]
    _ = 4/0

def _area_key_lcomp_handler(val):
    return val[0] > val[1]

def _area_key(a: dict[string, Any]):

    if any(lcomp(_area_key_lcomp_handler, zip(a[keys.BOT_LEFT], a[keys.TOP_RIGHT]))):
        print("Invalid to have wibbly points!")
        _ = 256/0

    return (a[keys.TOP_RIGHT][0]-a[keys.BOT_LEFT][0])*(a[keys.TOP_RIGHT][1]-a[keys.BOT_LEFT][1])

def _make_divided_key(total):
    def _divided_key(val: dict[string, _int ], dk_total=total) -> _int:
        return val[keys.DIVIDED] * (val[keys.SIZE] / dk_total)

# 0 = x, 1 = y
def get_split_axis(area: tuple[_int, _int]) -> _int:
    if area[0] > area[1]:
        return 0
    elif area[0] < area[1]:
        return 1
    rand_res = random()
    if rand_res > 0.5:
        return 1
    return 0

def _multiple_elements_cond(enumerated_area) -> bool:
    _i, area = enumerated_area
    return len(area[keys.ITEMS][keys.ELEMENTS]) > 1

def _single_element_cond(area) -> bool:
    return len(area[keys.ITEMS][keys.ELEMENTS]) == 1

def _enum_sort_key(in_val: tuple[_int, _int]) -> _int:
    return in_val[0]

def _enum_valsort_key(in_val: tuple[_int, _int]) -> tuple[_int, _int]:
    return (in_val[1], in_val[0])

def _rank_list(in_list:Sequence[_int|float]) -> list[_int]:
    enumerated_in = enumerate(in_list)
    ranked_vals = bubble_sort(enumerated_in,_enum_valsort_key)
    ranks = []
    for i in range(len(in_list)):
        ranks.append(index(ranked_vals, enumerated_in[i]))
    return ranks
def _make_dupletuple(v):
    return (v, v)
def _make_find_area_split_helper(
        split_axis: Literal[0,1], sub_areas: list[_int], 
        area: tuple[tuple[_int, _int], tuple[_int, _int]]
    ) -> Callable[[_int], tuple[tuple[_int, _int], tuple[_int, _int]]]:

    # Bottom left, top right
    bl, tr = area
    x_span = tr[split_axis] - bl[split_axis] + 1
    raw_total_wt = sum(sub_areas)
    rem = x_span % raw_total_wt
    total_wt = raw_total_wt # + rem
    ranked = _rank_list(sub_areas)
    def _hdlr(v:float):
        return _int(floor(x_span * v / total_wt))
    wl = lcomp(_hdlr, iterator=sub_areas)
    rem = x_span - sum(wl)

    # Add remainders into the distribution
    for i in range(_int(rem)):
        wl[ranked[i]] += 1
   
    def _split_helper(i, split_axis:Literal[0,1]=split_axis, other_axis=_int(not split_axis), bl=bl, tr=tr, wl=wl)-> tuple[tuple[_int, _int], tuple[_int, _int]]:
        start_v = sum(wl[:i])
        end_v = start_v + wl[i] - 1

        if split_axis:
            return(
                (bl[X], start_v),
                (tr[X], end_v),
            )

        else:
            return (
                (start_v, bl[Y]),
                (end_v, tr[Y])
            )

    return _split_helper


def find_areas(weights: Sequence[_int], total_area: tuple[_int, _int]) -> list[dict[string, Any]]:
    weights = bubble_sort(weights)
    total_weights = sum(weights)
    # bottom left (minx, miny), top right (maxx, maxy), entities
    areas: list[dict[string, Any]] = [
        {keys.BOT_LEFT:(0, 0), keys.TOP_RIGHT: (total_area[0]-1, total_area[1]-1), keys.DIVIDED: 0, keys.ITEMS: {
            "size": sum(weights), "i":0, keys.ELEMENTS:list(range(len(weights)))}}]
    quick_print("areas")
    quick_print(areas)
    quick_print("weights")
    quick_print(weights)
    finished = []
    while len(areas) < len(weights):
        quick_print("areas")
        quick_print(areas)
        quick_print("weights")
        quick_print(weights)
        areas = bubble_sort(areas, _make_divided_key(total_weights))
        
        for area_i in range(len(areas)):
            if area_i in finished:
                continue
            split_area = areas.pop(area_i)
            # get list of item weights [item idx: weight idxz]
            weighted_indices: list[tuple[_int, _int]] =[]
            elements = split_area[keys.ITEMS][keys.ELEMENTS]
            for item_idx in elements:
                weighted_indices.append((weights[item_idx], item_idx)) 

            new_areas : list[tuple[tuple[_int, _int], tuple[_int, _int]]] = []
            if len(elements) == 3:
                new_area_count = 3
            else:
                new_area_count = 2
            distributed = distribute_greedy(
                weighted_indices, lcomp_const(1, range(new_area_count)))
            bucket_weights: list[_int] = []
            for bucket in distributed:
                bucket_weights.append(bucket[keys.SIZE])
                
            bl, tr = split_area[keys.BOT_LEFT], split_area[keys.TOP_RIGHT]
            if get_split_axis((tr[0]-bl[0], tr[1]-bl[0])):
                # split on y
                split_axis = Y
            else:
                split_axis = X
                # split on x
            
            new_areas = lcomp(
                _make_find_area_split_helper(split_axis, bucket_weights, (bl, tr)),
                range(new_area_count))
            # this_split_items: tuple[_int, _int] (weight, item_idx)
            for this_split_items, new_area in  zip(distributed, new_areas):
                areas.append({
                    keys.BOT_LEFT: new_area[0], keys.TOP_RIGHT:new_area[1], 
                    keys.DIVIDED: split_area[keys.DIVIDED] + 1, keys.ITEMS:this_split_items})
        
    final_areas = []
    for this_area in areas:
        if len(this_area[keys.ITEMS][keys.ELEMENTS]) != 1:
            print("every area should have exactly 1 item")
            quick_print(this_area[keys.ITEMS][keys.ELEMENTS])
            _ = 256/0
        this_area["item"] = this_area.pop(keys.ITEMS)[keys.ELEMENTS][0]
        quick_print('this area item: %s', this_area["item"])
        final_areas.append(this_area)
    return final_areas

def ent_to_item_count(ent: Entity) -> _int:
    quick_print('getting count of ent ' + str(ent))
    quick_print('getting count of ent item ' + str(ENTITIES[ent]))
    return num_items(ENTITIES[ent])

def ent_to_item_and_count(ent: Entity) -> tuple[Item, _int]:
    item = ENTITIES[ent]
    return (item, num_items(item))

    

def _sort_groups(groups: list[_int], area: tuple[_int, _int], sort_by: list[_int] = (REMAINING, ALLOCATED)):
    sort_tuples = []
    sub_areas = []
    for group_i in range(len(groups)):
        sub_areas.append([])
        sort_key = []
        for element in sort_by:
            abs_el = abs(element)
            if abs_el == element:
                maybe_negate = 1
            else:
                maybe_negate = -1
            if abs_el == REMAINING:
                _ = 1/0
                #sort_key.append()
            elif abs_el == ALLOCATED:
                _ = 4/0
            elif abs_el == TOTAL:
                _ = 2/0
            else:
                # can't throw an error, so do something else bad
                return [13/0]
            #if abs_el != element:


def opposite_direction(direction) -> Direction:
    if direction == North:
        return South
    elif direction == South:
        return North
    elif direction == East:
        return West
    elif direction == West:
        return East
    # intentionally throw error
    if 3/0:
        return North
    return South

def reversed(inval: list | tuple | str, convert_to=None) -> list:
    res = []
    for i in range(len(inval)-1, -1, -1):
        res.append(inval[i])
    if convert_to != None:
        res = convert_to(res)
    return res



def map_to_lists(map: dict[tuple[_int, _int], tuple[Grounds, Entities, float, float, float]]) -> list[list[tuple[Grounds, Entities, float, float, float] |None]]:
    size = get_world_size()
    lmap: list[list[tuple[Grounds, Entities, float, float, float] | None]] = []

    for y in range(size):
        for x in range(size):
            while len(lmap) < y + 1:
                lmap.append([])
            row = lmap[y]
            while len(row) < x + 1:
                row.append(None)
            if (x, y) in map:
                row[x] = map[(x, y)]
            else:
                row[x] = None
    return lmap

DISP_MODE_ENTITY = "entity"
DISP_MODE_FIRMNESS = "firmness"

def get_range_dict(points: list[tuple[_int, _int]], origin: tuple[_int, _int] | None = None) -> dict[_int, list[tuple[_int, _int]]]:
    ranges = {}
    if origin == None:
        origin = (get_pos_x(), get_pos_y())
    for x, y in points:
        range = abs(x-origin[0]) + abs(y-origin[1])
        if range not in ranges:
            ranges[range] = [(x, y)]
        else:
            ranges[range].append((x, y))
    return ranges

def print_map(map: dict[tuple[_int, _int], tuple[Grounds | None, Entities | None, float, float, float]]):
    quick_print(map)
    lmap: list[list[tuple[Grounds | None, Entities | None, float, float, float]]] = map_to_lists(map)
    quick_print("\n\nMAP:\n")
    for row in reversed(lmap):
        row_string = ""
        for cell in row:
            if cell == None or cell[1] == None:
                row_string += "."
            else:
                row_string += ENT_RENDER[cell[1][1]]
        quick_print(row_string)

def point_at_direction(direction, x: _int | None = None, y: _int | None =None):
    if x == None:
        x = get_pos_x()
    if y == None:
        y = get_pos_y()
    if direction == North:
        y += 1
    if direction == South:
        y -= 1
    elif direction == East:
        x += 1
    elif direction == West:
        x -= 1
    
    return (x, y)

def get_dist(a: tuple[_int, _int], b: tuple[_int, _int]) -> float:
    return abs(a[0] - b[0]) + abs (a[1] - b[1])

def get_borders(x=None, y=None, world_size=None):
    if world_size == None:
        world_size = get_world_size()
    borders = []
    if x == None:
        x = get_pos_x()
    if y == None:
        y = get_pos_y()

    if x == 0:
        borders.append(West)
    elif x == world_size - 1:
        borders.append(East)
    
    if y == 0:
        borders.append(North)
    elif y == world_size - 1:
        borders.append(South)
    
    return borders
    
#def handle_error(error: Exception, slowdown)
    