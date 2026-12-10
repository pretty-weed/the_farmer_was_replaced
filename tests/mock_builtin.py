real_range = range
# Redefinition as self keeps it in our namespace like __builtin__.py has
from collections.abc import Callable as Callable  # noqa: PLC0414
from collections.abc import Collection as Collection
from collections.abc import Container as Container
from collections.abc import Iterable as Iterable
from collections.abc import Iterator as Iterator
from collections.abc import Sequence as Sequence
from enum import Enum, EnumType
from inspect import isclass
from logging import addLevelName, getLevelNamesMapping, getLogger
from os import getenv
from types import MethodType
from typing import Any, TypeAlias, overload
from unittest import addModuleCleanup, mock

__import__ = __import__

from __builtins__ import Direction as Direction
from __builtins__ import East as East
from __builtins__ import Item as Item
from __builtins__ import North as North
from __builtins__ import South as South
from __builtins__ import Unlock as Unlock
from __builtins__ import Unlocks as Unlocks
from __builtins__ import West as West
from __builtins__ import _int as _int
from __builtins__ import string as string

_mocks = {}
__map_size__ = 12
__pos__: list[float] = [0, 0, 0]


class TypeableMock(mock.MagicMock):
	def __or__(self, other: Any) -> Any:
		return Any

	def __ror__(self, other: Any) -> Any:
		return Any

RANDOM_VALS = [
	0.44059626777349836, 0.6853136308990638, 0.4549735609977573, 
	0.017180394501828733, 0.82789113214362371, 0.9135542230905489, 
	0.79976967317757144, 0.15163294061405463, 0.027815110325920434, 
	0.9946858858947503, 0.28460702489961254, 0.31055104381351699, 
	0.30659342305212434, 0.5272292204946878, 0.2315054011358142, 
	0.062190601274830004, 0.7786829042763792, 0.10568564991306606, 
	0.6273174042984829, 0.6234769650908851, 0.9925206260667667, 
	0.2954150419120154, 0.8779572887375725, 0.11046989484148406, 
	0.5050080231734101]


def range(v):
	return real_range(int(v))

def __getattr__(name: string):
	"""
	Return mocks when present
	This should be near/at top of module, above any @mock_builtin decorated
	functions
	"""

	if name not in _mocks:
		_mocks[name] = mock.MagicMock(name=f"mock_builtin.{name}")
	return _mocks[name]


@overload
def mock_builtin[**P, R](
	mock_effect: type[R],
	*,
	side_effect: type[R] | None = None,
	callable_mock: bool = True,
)-> type[R]: ...

@overload
def mock_builtin[**P, R](
	mock_effect: Callable[P, R],
	*,
	side_effect: Callable[..., Any] | None = None,
	callable_mock: bool = True,
) -> Callable[P, R]: ...

@overload
def mock_builtin[**P, R](
	mock_effect: None = None,
	*,
	side_effect: Callable[..., Any] | None = None,
	callable_mock: bool = True,
) -> Callable[[Callable[P, R]], Callable[P, R]]: ...


def mock_builtin[**P, R](
		mock_effect: type[R] | Callable[P, R] | None =None, 
		# Todo better name for side_effect, maybe
		side_effect: type[R] | Callable[P, R] | None=None, 
		callable_mock: bool =True) -> Callable[P, R] | Callable[[Callable[P, R]], Callable[P, R]]:
	

	def _register_mock(obj: type[R] | Callable[P, R] ):
		target_obj = side_effect if side_effect is not None else obj

		to_mock = target_obj.__name__.strip("_")
		assert to_mock != target_obj.__name__, (
			f"Function name '{target_obj.__name__}' must have leading/trailing underscores"
		)

		if callable_mock:
			assert callable(target_obj)
			if isclass(target_obj):
				if issubclass(obj, Enum):
					mocker = TypeableMock
				else:
					mocker = mock.MagicMock
				created_mock = mocker(
					name=f"mock_builtin.{to_mock}", spec=side_effect or obj, wraps=side_effect or obj)
				
				if issubclass(obj, Enum):
					_mocks[to_mock] = created_mock
					return obj

				def _mocked_init(self: Any, *args: Any, **kwargs: Any) -> None:
					created_mock(*args, **kwargs)
					obj.__init__(self, *args, **kwargs)

				MockedClass = type(
					obj.__name__,
					(obj,),
					{
						"__init__": _mocked_init,
						"_mock": created_mock,
					},
				)
				return MockedClass
			else:
				created_mock = mock.MagicMock(
					name=f"mock_builtin.{to_mock}", 
					spec=target_obj,
					wraps=target_obj,
					side_effect=target_obj)
		
		else:
			patcher  = mock.patch(f"__builtins__.{to_mock}", )
			created_mock = patcher.start()
			addModuleCleanup(patcher.stop)
		_mocks[to_mock] = created_mock
		return created_mock
	
	def decorator(o: type[R] | Callable[P, R])-> type[R] | Callable[P, R]:
			
		if isclass(o):
			return _register_mock(o)
		created_mock = _register_mock(o)
			
		def decorated(*args: P.args, **kwargs: P.kwargs) -> R:
			return created_mock()
		return decorated

	if mock_effect is not None:
		return decorator(mock_effect)

	return decorator
		
LOGGER_NAME = getenv("LOGGER_NAME", __name__)
LOG_LEVEL = getLevelNamesMapping()[getenv("LOG_LEVEL", "WARNING").upper()]
LOGGER = getLogger("__name__")
LOGGER.setLevel(LOG_LEVEL)

OUTPUT_LEVEL = max(getLevelNamesMapping().values()) + 10
addLevelName(int(OUTPUT_LEVEL), "TEST_OUTPUT")



def output(self, message, *args, **kwargs):
	if self.isEnabledFor(OUTPUT_LEVEL):
		self._log(OUTPUT_LEVEL, message, args, **kwargs)

LOGGER.output = MethodType(output, LOGGER)

random_patcher = mock.patch("__builtins__.random", side_effect=RANDOM_VALS)
_mocks["random"] = random_patcher.start()
addModuleCleanup(random_patcher.stop)

@mock_builtin
class __Entity__:
	def __init__(self, name: string):
		self._name = name
		super().__init__()
	def __str__(self) -> string:
		return f"Entities.{self._name}"

class _EntityEnumMeta(EnumType, type(__Entity__)):
	pass
@mock_builtin
class __Entities__(__Entity__, Enum, metaclass=_EntityEnumMeta):
	Apple = ("Apple",)
	Bamboo = ("Bamboo",)
	Carrot = ("Carrot",)
	Cactus = ("Cactus",)
	Tree = ("Tree",)
	Bush = ("Bush",)
	Pumpkin = ("Pumpkin",)
	Dead_Pumpkin = ("Dead_Pumpkin",)
	Grass = ("Grass",)
	Hay = ("Hay",)
	Sunflower = ("Sunflower", )

@mock_builtin
class __Ground__:
	def __init__(self, name: string):
		self._name = name
		super().__init__()
	def __str__(self) -> string:
		return f"Grounds.{self._name}"
class _GroundEnumMeta(EnumType, type(__Ground__)):
	pass
@mock_builtin
class __Grounds__(__Ground__, Enum, metaclass=_GroundEnumMeta):
	Basalt = ("Basalt", )
	Bedrock = ("Bedrock", )
	Blue_Block = ("Blue Block", )
	Clay = ("Clay", )
	Coal = ("Coal", )
	Dirt = ("Dirt", )
	Dry_Rice_Terrace = ("Dry_Rice_Terrace", )
	Dynamite = ("Dynamite", )
	Grassland = ("Grassland", )
	Green_Block = ("Green Block", )
	Iron = ("Iron", )
	Limestone = ("Limestone", )
	Loam = ("Loam", )
	Mushroom = ("Mushroom", )
	Perlite = ("Perlite", )
	Petrified_Pumpkin = ("Petrified Pumpkin", )
	Quartz = ("Quartz", )
	Red_Block = ("Red Block", )
	Rice_Terrace = ("Rice Terrace", )
	Rock = ("Rock", )
	Sand = ("Sand", )
	Soil = ("Soil", )
	Soot = ("Soot", )
	Treasure_Goal = ("Treasure Goal", )
	Treasure_Map = ("Treasure Map", )
	Treasure_Path = ("Treasure Path", )


@mock_builtin
class __Item__:
	def __init__(self, name: string):
		self._name = name
		super().__init__()
	def __str__(self) -> string:
		return f"Items.{self._name}"
class _ItemEnumMeta(EnumType, type(__Item__)):
	pass
@mock_builtin
class __Items__(__Item__, Enum, metaclass=_ItemEnumMeta):
	Hay = ("Hay", )
	Carrot = ("Carrot", )
	Wood = ("Wood", )
	Rice = ("Rice", )
	Pumpkin = ("Pumpkin", )
	Bamboo = ("Bamboo", )

def _dir_name(direction: Direction) -> string:
	return {
		North: "North",
		East: "East",
		South: "South",
		West: "West"
	}[direction]

_x = 0
_y = 1
_z = 2

optionalInt: TypeAlias = float | None

_SETUP_ARGS = {
	"move": (East,)
}

@mock_builtin
def __get_world_size__() -> float:
	return __map_size__

assert __get_world_size__() == 12

@mock_builtin
def __get_pos_x__() -> float:
	return __pos__[_x]

__get_pos_x__()
@mock_builtin
def __get_pos_y__() -> float:
	return __pos__[_y]

__get_pos_y__()
@mock_builtin
def __get_pos_z__() -> float:
	return __pos__[_z]

@mock_builtin
def __quick_print__(*vals):
	LOGGER.output(*vals)

def reset_all():
	"""Helper to clear call history between tests."""
	for mock in _mocks.values():
		mock.reset_mock()
	global __pos__
	__pos__ = [0, 0, 0]

@mock_builtin
def __move__(direction: Direction, /) -> bool:
	pos = get_pos()
	LOGGER.debug(f"before move pos: {pos}")
	if direction == North:
		if pos[_y] == __map_size__-1:
			set_pos(y=0)
		else:
			set_pos(y=__pos__[_y] + 1)
	elif direction == East:
		if pos[_x] == __map_size__-1:
			set_pos(x=0)
		else:
			set_pos(x=__pos__[_x] + 1)
	elif direction == South:
		if pos[_y] == 0:
			set_pos(y=__map_size__-1)
		else:
			set_pos(y=__pos__[_y]-1)
	elif direction == West:
		if pos[_x] == 0:
			set_pos(x=__map_size__-1)
		else:
			set_pos(x=__pos__[_x]-1)
	else:
		raise TypeError(f"{direction} is not a Direction")
	LOGGER.debug(f"after move pos: {__pos__}")
	return True

def set_map_size(size: float):
	global __map_size__ 
	__map_size__ = size

def get_pos()-> tuple[float, float, float]:
	return tuple[float, float, float](__pos__)

def set_pos(x: optionalInt = None, y: optionalInt = None, z: optionalInt = None) -> tuple[float, float, float]:
	msg = ""
	if x is not None:
		x_low, x_high = x < 0, x >= __map_size__
		if x_low:
			msg += f"X is too small ({x})"
		elif x_high:
			msg += f"X is too large({x}>={__map_size__})"
	if y is not None:
		y_low, y_high = y < 0, y >= __map_size__
		if y_low:
			msg += f"Y is too small ({y})"
		elif y_high:
			msg += f"Y is too large({y}>={__map_size__})"

	
	if msg:
		raise ValueError(msg)
	if x is not None:
		__pos__[0] = x
	if y is not None:
		__pos__[1] = y
	if z is not None:
		__pos__[2] = z
	
	
	
	return get_pos()
