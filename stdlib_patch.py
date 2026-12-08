

from __builtins__ import Any, Collection, Iterable, string


def enumerate(vals: Collection[Any])-> list[tuple[int, Any]]:
    res = []
    for i in range(len(vals)):
        res.append((i, vals[i]))
    return res

def lcomp_const(val: Any, iterator, condition=None) -> list:
    res = []
    if condition != None:
        for item in iterator:
            if not condition(item):
                continue
            res.append(val)
    else:
        for item in iterator:
            res.append(val)
    return res

def gcd(a: float, b: float) -> float:
    while b != 0:
        a, b = b, a%b
    return a
                

def lcomp(handler, iterator, condition=None)-> list:
    res = []
    for item in iterator:
        if condition != None and not condition(item):
            continue
        elif handler == None:
            res.append(item)
        else:
            res.append(handler(item))
    return res

def lcomp_obj_key(key_or_idx: Any, iterator: Iterable, condition=None) -> list:
    res = []
    for item in iterator:
        if condition != None and not condition(item):
            continue
        res.append(item[key_or_idx])
    return res

def lcomp_idx_getter(iterator, indices, condition=None):
    if condition == None:
        def _new_cond(i):
            return i in indices
    else:
        def _new_cond(i):
            return i in indices and condition(i)

    return lcomp(None, iterator, _new_cond)

def dcomp(handler, iterator, condition=None) -> dict:
    res = {}
    for item in iterator:
        if condition != None and not condition(item):
            continue
        k, v = handler(item)
        res[k] = v
    return res

def zip(a: list | tuple | set, b: list | tuple | set) -> list:
    res = []
    a = list(a)
    b = list(b)
    for i in range(min([len(a), len(b)])):
        res.append((a[i], b[i]))
    return res
def index(container: list | tuple, val: Any) -> int | None:
    for i in range(len(container)):
        if container[i] == val:
            return i
    return None

def split(in_str, splitter):
    res = []
    current = ""
    skip = 0

    if len(in_str) < len(splitter):
        return [in_str]
    i = 0
    for i in range(len(in_str) - len(splitter) + 1):
        if skip:
            skip -= 1
            continue
        hunk = in_str[i:i+len(splitter)]
        if hunk == splitter:
            res.append(current)
            current = ""
            if i == len(in_str) - len(splitter):
                res.append('')
                return res
            skip = len(splitter) -1
        elif len(hunk) < len(splitter):
            res.append(current + hunk)
            break
        else:
            current += in_str[i]
    res.append(current+ in_str[i+1:])
    return res



def get(in_dict, key, default_val=None):
    if key in in_dict:
        return in_dict[key]
    return default_val

def setdefault(in_dict, key, default_val):
    if key in in_dict:
        return in_dict[key]
    in_dict[key] = default_val
    return default_val

def items(in_dict: dict) -> list[tuple[Any, Any]]:
    res = []
    for k in in_dict:
        res.append((k, in_dict[k]))
    return res

def values(in_dict: dict) -> list[Any]:
    res = []
    for k in in_dict:
        res.append(in_dict[k])
    return res

def _multi_split_hunk_helper(in_str:string, cursor: int, splitter_lens) -> list[tuple[int, string]]:
    res = []
    for sl in splitter_lens:
        res.append((sl, in_str[cursor:cursor+sl]))
    return res

def multi_split(in_str, splitters) -> list[string]:
    splitter_lens = {}
    for splitter in splitters:
        setdefault(splitter_lens, len(splitter), []).append(splitter)
    min_split_len = min(splitter_lens)
    max_split_len = max(splitter_lens)
    current = ""
    res = []
    continue_on = True
    skip = 0
    if len(in_str) < min_split_len:
        return [in_str]
    i = 0
    for i in range(len(in_str) - min_split_len + 1):
        if skip:
            skip -= 1
            continue
        
        for split_len, hunk in _multi_split_hunk_helper(in_str, i, splitter_lens):
            if hunk in splitter_lens[split_len]:
                res.append(current)
                current = ""
                skip = split_len -1
                if i == len(in_str) - min_split_len:
                    res.append("")
                    return res
            elif len(hunk) < min_split_len:
                res.append(in_str[i] + current + hunk)
                continue_on = False
                break
            else:
                current += in_str[i]
        if continue_on:
            continue

        
        break
    res.append(current+ in_str[i+1:])
    return res

def format(template, v0=None, v1=None, v2=None, v3=None, v4=None, v5=None, v6=None):
    split_template = multi_split(template, ["%d", "%s"])
    defined = []
    res = ""
    for val in [v0, v1, v2, v3, v4, v5, v5]:
        if val == None:
            break
        defined.append(val)
    
    if len(split_template) -1 != len(defined):
        print("wrong number of values (" + str(len(defined)) + ") [" + str (defined) + "] for template (needs " + str(len(split_template)-1) + ") ["+ template + "]")
        3/0
    for i in range(len(split_template)-1):
        res += split_template[i] + str(defined[i])
    res += split_template[-1]
    return res

def sum(vals: Collection[int | float] ) -> int | float:
    res = 0
    for val in vals:
        res += val
    return res

def ciel(val: float) -> float:
    fv = floor(val)
    if fv == val:
        return val
    return fv + 1.0


def floor(val: float) -> float:
    return val - (val % 1.0)


def round(val: float) -> float:
    if (val % 1.0) >= 5.0:
        return ciel(val)
    return floor(val)