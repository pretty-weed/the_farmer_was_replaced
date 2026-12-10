import argparse
import json
import re
from pathlib import Path

import libcst as cst

TFWR_APP_ID = 2060160
_VDF_CANDIDATES = [
    # native
    Path.home() / ".local/share/Steam/steamapps/libraryfolders.vdf",
    # Legacy
    Path.home() / ".steam/steam/steamapps/libraryfolders.vdf",
    # Flatpak
    Path.home()
    / ".var/app/com.valvesoftware.Steam/data/Steam/steamapps/libraryfolders.vdf",
    Path.home()
    / ".var/app/com.valvesoftware.Steam/.local/share/Steam/steamapps/libraryfolders.vdf",
]

def _get_prefix_path(app_id: str = str(TFWR_APP_ID)):
    pfx_path = None
    for vdf in _VDF_CANDIDATES:
        if not vdf.exists():
            continue
        content = vdf.read_text(encoding="utf-8", errors="ignore")
        blocks = re.findall(
            r'"path"\s+"([^"]+)".*?"apps"\s*\{([^}]*)\}', content, re.DOTALL
        )
        for lib_path, apps in blocks:
            if f'"{app_id}"' in apps:
                pfx_path = Path(lib_path) / f"steamapps/compatdata/{app_id}/pfx"
                break
        if pfx_path:
            break

    if not pfx_path or not (pfx_path / "user.reg").exists():
        raise FileNotFoundError("Could not locate Proton prefix for App ID 2060160.")
    return pfx_path

def get_tfwr_save_dir(app_id: str = str(TFWR_APP_ID), save: str | None = None) -> Path:

    pfx_path = _get_prefix_path(app_id)

    # `A520A1A4-1780-4FF6-BD18-167343C5AF16` is the Windows KnownFolderID GUID 
    # for LocalLow in user.reg
    reg_text = (pfx_path / "user.reg").read_text(
        encoding="utf-8", # did have errors=ignore, I forget why
    )
    match = re.search(
        r'"\{A520A1A4-1780-4FF6-BD18-167343C5AF16\}"="([^"]+)"', reg_text
    )
    if not match:
        raise FileNotFoundError("Could not resolve LocalLow path in user.reg.")

    win_path = match.group(1).replace(r"\\", "/")
    rel_path = re.sub(r"^[A-Za-z]:/", "", win_path)
    locallow_dir = pfx_path / "drive_c" / rel_path

    # 3. Find the active save slot directory inside Saves/
    slot_dirs = [
        slot
        for saves_root in locallow_dir.rglob("Saves")
        for slot in saves_root.iterdir()
        if slot.is_dir()
        and (save is None or re.search(save, slot.name) is not None)
    ]

    if not slot_dirs:
        raise FileNotFoundError("No save slot folders found inside Saves/.")
        
    # Return the most recently modified save slot
    # max signature from builtins can conflict with max(), so use sorted()[-1]
    return sorted(slot_dirs, key=lambda d: d.stat().st_mtime)[-1]

# ToDo wait for use
DEFAULT_SAVE_DIR = get_tfwr_save_dir()

class TypeHintExtractorAndStripper(cst.CSTTransformer):
    """Extracts type annotations by scope and removes them from the CST."""

    def __init__(self):
        """
        ## Class attributes:
        `scope_stack`: stack 'o scopes
        `annotations`: Stores mappings in form: {
            "ClassName.func_name": {
                "params": {
                    "x": "int"
                }, 
                "return": "str", 
                "vars": {"y": "float"}
            }
        }
        """
        self.scope_stack: list[str] = []
        self.annotations: dict[str, dict] = {"": {"params": {}, "return": None, "vars": {}}}

    def _current_scope(self) -> str:
        return ".".join(self.scope_stack)

    def _ensure_scope(self, scope_key: str):
        if scope_key not in self.annotations:
            self.annotations[scope_key] = {"params": {}, "return": None, "vars": {}}

    def visit_ClassDef(self, node: cst.ClassDef) -> bool:
        self.scope_stack.append(node.name.value)
        return True

    def leave_ClassDef(self, original_node: cst.ClassDef, updated_node: cst.ClassDef) -> cst.ClassDef:
        self.scope_stack.pop()
        return updated_node

    def visit_FunctionDef(self, node: cst.FunctionDef) -> bool:
        self.scope_stack.append(node.name.value)
        scope_key = self._current_scope()
        self._ensure_scope(scope_key)

        # Record return annotation
        if node.returns:
            self.annotations[scope_key]["return"] = cst.Module([]).code_for_node(node.returns.annotation)

        # Record parameter annotations
        all_params = (
            list(node.params.posonly_params)
            + list(node.params.params)
            + list(node.params.kwonly_params)
        )
        if node.params.star_arg and isinstance(node.params.star_arg, cst.Param):
            all_params.append(node.params.star_arg)
        if node.params.star_kwarg:
            all_params.append(node.params.star_kwarg)

        for param in all_params:
            if param.annotation:
                self.annotations[scope_key]["params"][param.name.value] = cst.Module([]).code_for_node(
                    param.annotation.annotation
                )
        return True

    def leave_FunctionDef(self, original_node: cst.FunctionDef, updated_node: cst.FunctionDef) -> cst.FunctionDef:
        self.scope_stack.pop()
        # Strip return type hint
        return updated_node.with_changes(returns=None)

    def leave_Param(self, original_node: cst.Param, updated_node: cst.Param) -> cst.Param:
        # Strip parameter type hint
        return updated_node.with_changes(annotation=None)

    def leave_AnnAssign(
        self, original_node: cst.AnnAssign, updated_node: cst.AnnAssign
    ) -> cst.BaseSmallStatement | cst.RemovalSentinel:
        scope_key = self._current_scope()
        self._ensure_scope(scope_key)

        if isinstance(original_node.target, cst.Name):
            var_name = original_node.target.value
            self.annotations[scope_key]["vars"][var_name] = cst.Module([]).code_for_node(
                original_node.annotation.annotation
            )

        # If it had a value (e.g., x: int = 5), convert to normal Assign (x = 5)
        if updated_node.value is not None:
            return cst.Assign(
                targets=[cst.AssignTarget(target=updated_node.target)],
                value=updated_node.value,
            )
        # If it was a declaration-only hint (e.g., x: int), remove the statement
        return cst.RemoveFromParent()


class TypeHintRestorer(cst.CSTTransformer):
    """Restores extracted type annotations onto a modified CST."""

    def __init__(self, annotations: dict[str, dict]):
        self.annotations = annotations
        self.scope_stack: list[str] = []
        self.restored_vars_in_scope: set[tuple[str, str]] = set()

    def _current_scope(self) -> str:
        return ".".join(self.scope_stack)

    def visit_ClassDef(self, node: cst.ClassDef) -> bool:
        self.scope_stack.append(node.name.value)
        return True

    def leave_ClassDef(self, original_node: cst.ClassDef, updated_node: cst.ClassDef) -> cst.ClassDef:
        self.scope_stack.pop()
        return updated_node

    def visit_FunctionDef(self, node: cst.FunctionDef) -> bool:
        self.scope_stack.append(node.name.value)
        return True

    def leave_Param(self, original_node: cst.Param, updated_node: cst.Param) -> cst.Param:
        scope_key = self._current_scope()
        param_name = updated_node.name.value
        saved_type = self.annotations.get(scope_key, {}).get("params", {}).get(param_name)

        if saved_type and updated_node.annotation is None:
            ann_node = cst.Annotation(annotation=cst.parse_expression(saved_type))
            return updated_node.with_changes(annotation=ann_node)
        return updated_node

    def leave_FunctionDef(self, original_node: cst.FunctionDef, updated_node: cst.FunctionDef) -> cst.FunctionDef:
        scope_key = self._current_scope()
        saved_return = self.annotations.get(scope_key, {}).get("return")
        self.scope_stack.pop()

        if saved_return and updated_node.returns is None:
            ret_node = cst.Annotation(annotation=cst.parse_expression(saved_return))
            return updated_node.with_changes(returns=ret_node)
        return updated_node

    def leave_Assign(self, original_node: cst.Assign, updated_node: cst.Assign) -> cst.BaseSmallStatement:
        # Restore variable annotations on the first assignment in that scope
        if len(updated_node.targets) == 1 and isinstance(updated_node.targets[0].target, cst.Name):
            scope_key = self._current_scope()
            var_name = updated_node.targets[0].target.value
            saved_type = self.annotations.get(scope_key, {}).get("vars", {}).get(var_name)

            if saved_type and (scope_key, var_name) not in self.restored_vars_in_scope:
                self.restored_vars_in_scope.add((scope_key, var_name))
                return cst.AnnAssign(
                    target=updated_node.targets[0].target,
                    annotation=cst.Annotation(annotation=cst.parse_expression(saved_type)),
                    value=updated_node.value,
                )
        return updated_node


def export_stripped(src: Path, annot_state_dir: Path, save_dir: Path = DEFAULT_SAVE_DIR, ):
    if not annot_state_dir.exists():
        annot_state_dir.mkdir(parents=True)
    annot_state = annot_state_dir.joinpath(src.with_suffix(".json").name)
    source_code = src.read_text(encoding="utf-8")
    tree = cst.parse_module(source_code)
    dest = save_dir.joinpath(src.name)
    transformer = TypeHintExtractorAndStripper()
    stripped_tree = tree.visit(transformer)

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(stripped_tree.code, encoding="utf-8")
    annot_state.write_text(json.dumps(transformer.annotations, indent=2), encoding="utf-8")
    print(f"Exported stripped code to {dest} and saved hints to {annot_state}")


def import_and_restore(file_name: str | None, annot_state_dir: Path, dest: Path=Path("."), save_dir: Path = DEFAULT_SAVE_DIR):

    if file_name is None:
        # handle all files in the state files
        for annot_file in annot_state_dir.glob("*.json"):
            if annot_file.with_suffix("").name == "__builtins__.py":
                continue
            import_and_restore(annot_file.with_suffix(".py").name, annot_state_dir, dest, save_dir)
        return 
    
    py_name = Path(file_name).with_suffix(".py").name
    annot_state = annot_state_dir.joinpath(file_name).with_suffix(".json")
    annotations = json.loads(annot_state.read_text(encoding="utf-8"))
        
    game_file = save_dir.joinpath(py_name)
    modified_code = game_file.read_text(encoding="utf-8")

    tree = cst.parse_module(modified_code)
    restorer = TypeHintRestorer(annotations)
    restored_tree = tree.visit(restorer)
    dest_file = dest.joinpath(py_name)
    dest_file.write_text(restored_tree.code, encoding="utf-8")
    print(f"Restored type hints into {dest} with modifications preserved.")

def _create_parser(parser: argparse.ArgumentParser | None = None) -> argparse.ArgumentParser:
    if parser is None:
        parser = argparse.ArgumentParser(description="Strip and restore Python type hints across copies.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    # Export command
    exp = subparsers.add_parser("export", help="Strip hints and copy to the game save dir")
    exp.add_argument("src", type=Path, help="Original typed Python file")
    exp.set_defaults(handler=export_stripped)

    # Import command, re-add annotations
    imp = subparsers.add_parser("import", help="Copy game file back and restore hints")
    imp.add_argument("file_name", nargs="?", type=str, help="name of file to import from the game")
    imp.add_argument("--dest", type=Path, help="Where to put restored/annotated file", default=Path("src"))
    imp.set_defaults(handler=import_and_restore)
    for sp in [exp, imp]:
        sp.add_argument("--annot_state_dir", "-A", type=Path, default=Path(".type_hints"), help="Path to stored hints dir")
        sp.add_argument("--save_dir", "--game_save_dir", "-S", type=Path, default=DEFAULT_SAVE_DIR)
    return parser


def main():
    parser = _create_parser()
    parsed = parser.parse_args()
    print(f"ns: {parsed}")
    parsed.handler(**dict((k, v) for k, v in vars(parsed).items() if k not in ["handler", "command"]))

if __name__ == "__main__":
    main()