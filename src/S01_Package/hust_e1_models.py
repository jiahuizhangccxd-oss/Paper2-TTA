"""HUST E1 models built only from a verified, read-only MBGM source snapshot.

The private importer executes pinned Git blob bytes and never changes sys.path or
writes bytecode. Approved working fingerprints are checked separately, allowing
only their recorded checkout line-ending representation. The AST closure covers
module/class execution; deferred local imports remain outside its runtime whitelist.
"""
from __future__ import annotations

import ast
import builtins
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import sys
import threading
import types
from typing import Iterator

import numpy as np
import torch
from torch import nn


MBGM_COMMIT = "94878877b6267d65e94249eab96b672b6ced607f"
APPROVED_WORKING_SHA256 = {
    "src/mbgm/MaskModel.py": "cfc590f193742a437c90779ed96bb76c442cffb8ac0f76ce0efc073196573e8f",
    "src/mbgm/fusion_modules.py": "6e7d6781764a786315bfe26d22a1346d0bec1ad8f9211e35575d9364c6ee32a0",
    "src/mbgm/model_normalization.py": "45d47a192d9ff4baadbe8b6cf9282b5d4eb325cb547fc408ea32a35f1c42a04b",
}
EXPECTED_ACTIVE_PARAMETERS = {"VIB": 1_701_254, "ACOUSTIC": 1_697_414, "VA": 1_689_822}
_IMPORT_LOCK = threading.RLock()
_IMPORTERS: dict[str, "_VerifiedImporter"] = {}


def _sha256(contents: bytes) -> str:
    return hashlib.sha256(contents).hexdigest()


def _git(root: Path, *args: str) -> bytes:
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(root), *args],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )
    if result.returncode:
        raise RuntimeError(f"Cannot verify MBGM Git snapshot ({args[0]}).")
    return result.stdout


def _module_inventory(root: Path) -> dict[str, str]:
    paths = _git(root, "ls-tree", "-r", "--name-only", MBGM_COMMIT, "--", "src/mbgm").decode().splitlines()
    inventory = {}
    for path in paths:
        if not path.endswith(".py"):
            continue
        parts = path.removesuffix(".py").split("/")[1:]
        if parts[-1] == "__init__":
            parts.pop()
        inventory[".".join(parts)] = path
    if "mbgm" not in inventory or "mbgm.MaskModel" not in inventory:
        raise RuntimeError("The pinned MBGM package is incomplete.")
    return inventory


def _local_imports(tree: ast.AST, module: str, is_package: bool, inventory: dict[str, str]) -> set[str]:
    dependencies = set()
    package = module if is_package else module.rpartition(".")[0]

    class ImmediateImports(ast.NodeVisitor):
        def __init__(self):
            self.nodes = []

        def visit_FunctionDef(self, node):
            # Imports in a function body are deferred until that function is called.
            return

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_Import(self, node):
            self.nodes.append(node)

        visit_ImportFrom = visit_Import

    visitor = ImmediateImports()
    visitor.visit(tree)
    for node in visitor.nodes:
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            name = node.module or ""
            if node.level:
                name = importlib.util.resolve_name("." * node.level + name, package)
            names = [name]
            names.extend(f"{name}.{alias.name}" for alias in node.names if f"{name}.{alias.name}" in inventory)
        else:
            continue
        for name in names:
            if name == "mbgm" or name.startswith("mbgm."):
                if name not in inventory:
                    raise RuntimeError(f"Unresolved local MBGM import: {name}")
                dependencies.add(name)
                parent = name.rpartition(".")[0]
                while parent:
                    if parent not in inventory:
                        raise RuntimeError(f"Missing MBGM package initializer: {parent}")
                    dependencies.add(parent)
                    parent = parent.rpartition(".")[0]
    return dependencies


def _verified_sources(mbgm_root: str | Path):
    root = Path(mbgm_root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("mbgm_root must be a Git repository directory.")
    actual_root = Path(_git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve(strict=True)
    if actual_root != root or _git(root, "rev-parse", "HEAD").decode().strip() != MBGM_COMMIT:
        raise RuntimeError("MBGM repository root or HEAD differs from the approved snapshot.")
    inventory = _module_inventory(root)
    sources: dict[str, tuple[str, bytes]] = {}
    working_hashes = {}
    pending = ["mbgm", "mbgm.MaskModel"]
    while pending:
        module = pending.pop()
        if module in sources:
            continue
        relative = inventory[module]
        path = root / relative
        if not path.is_file() or path.is_symlink() or path.resolve(strict=True) != path:
            raise RuntimeError(f"MBGM dependency must be a regular, unredirected file: {relative}")
        contents = path.read_bytes()
        committed = _git(root, "show", f"{MBGM_COMMIT}:{relative}")
        working_hashes[relative] = _sha256(contents)
        if relative == "src/mbgm/__init__.py":
            if contents != committed:
                raise RuntimeError("MBGM package initializer differs from its pinned Git blob.")
        elif working_hashes[relative] != APPROVED_WORKING_SHA256.get(relative):
            raise RuntimeError(f"MBGM dependency differs from its approved working fingerprint: {relative}")
        if contents.replace(b"\r\n", b"\n") != committed.replace(b"\r\n", b"\n"):
            raise RuntimeError(f"MBGM working/blob difference is not only line endings: {relative}")
        tree = ast.parse(committed, filename=str(path))
        sources[module] = (relative, committed)
        pending.extend(_local_imports(tree, module, relative.endswith("/__init__.py"), inventory))
    if set(working_hashes) != set(APPROVED_WORKING_SHA256) | {"src/mbgm/__init__.py"}:
        raise RuntimeError("MBGM module-execution dependency closure differs from the approved four modules.")
    if _git(root, "rev-parse", "HEAD").decode().strip() != MBGM_COMMIT:
        raise RuntimeError("MBGM HEAD changed during verification.")
    return root, sources, working_hashes


def verify_dependency_source(mbgm_root: str | Path) -> dict:
    """Verify module/class-execution dependencies without importing MBGM code."""
    root, sources, working_hashes = _verified_sources(mbgm_root)
    return {"mbgm_commit": MBGM_COMMIT, "mbgm_root": str(root),
            "mbgm_dependency_sha256": {path: _sha256(data) for path, data in sorted(sources.values())},
            "mbgm_working_dependency_sha256": working_hashes,
            "mbgm_source_representation": "pinned_git_blob_execution+approved_working_fingerprints+lineending-only_difference"}


class _VerifiedImporter:
    """A package-local __import__ implementation backed by verified bytes only."""

    def __init__(self, root: Path, sources: dict[str, tuple[str, bytes]]):
        self.root = root
        self.sources = sources
        identity = "\n".join(f"{name}:{_sha256(data)}" for name, (_, data) in sorted(sources.items()))
        token = _sha256((str(root) + "\n" + identity).encode())[:24]
        self.namespace = f"_hust_e1_mbgm_{token}"
        self.identity = identity

    def _private(self, canonical: str) -> str:
        return self.namespace + canonical.removeprefix("mbgm")

    def _check_cached(self, name: str, module: types.ModuleType):
        relative, contents = self.sources[name]
        if (getattr(module, "__hust_verified_owner__", None) is not self
                or getattr(module, "__hust_verified_sha256__", None) != _sha256(contents)
                or getattr(module, "__file__", None) != str(self.root / relative)):
            raise RuntimeError(f"Unverified or stale MBGM module cache: {name}")

    def load(self, canonical: str) -> types.ModuleType:
        if canonical not in self.sources:
            raise RuntimeError(f"Import outside verified MBGM dependency closure: {canonical}")
        private = self._private(canonical)
        if private in sys.modules:
            module = sys.modules[private]
            self._check_cached(canonical, module)
            return module
        relative, contents = self.sources[canonical]
        is_package = relative.endswith("/__init__.py")
        parent_name, _, child = canonical.rpartition(".")
        parent = self.load(parent_name) if parent_name else None
        module = types.ModuleType(private)
        module.__file__ = str(self.root / relative)
        module.__package__ = private if is_package else private.rpartition(".")[0]
        module.__spec__ = importlib.util.spec_from_loader(private, loader=None, is_package=is_package)
        if is_package:
            # Empty path prevents import machinery from searching unverified files.
            module.__path__ = []
        module.__hust_verified_owner__ = self
        module.__hust_verified_sha256__ = _sha256(contents)
        safe_builtins = dict(vars(builtins))
        safe_builtins["__import__"] = self.import_module
        module.__dict__["__builtins__"] = safe_builtins
        sys.modules[private] = module
        try:
            exec(compile(contents, module.__file__, "exec", dont_inherit=True), module.__dict__)
        except BaseException:
            sys.modules.pop(private, None)
            raise
        if parent is not None:
            setattr(parent, child, module)
        return module

    def import_module(self, name, globals=None, locals=None, fromlist=(), level=0):
        canonical = name
        if level:
            resolved = importlib.util.resolve_name("." * level + name, globals["__package__"])
            if resolved == self.namespace or resolved.startswith(self.namespace + "."):
                canonical = "mbgm" + resolved.removeprefix(self.namespace)
            else:
                raise ImportError("Relative import escapes the verified MBGM namespace.")
        if canonical == "mbgm" or canonical.startswith("mbgm."):
            module = self.load(canonical)
            for item in fromlist or ():
                child = f"{canonical}.{item}"
                if item != "*" and not hasattr(module, item) and child in self.sources:
                    setattr(module, item, self.load(child))
            return module if fromlist else self.load("mbgm")
        return builtins.__import__(name, globals, locals, fromlist, level)


def _load_encoder(mbgm_root: str | Path):
    # Verify the module-execution closure before executing any MBGM source.
    with _IMPORT_LOCK:
        root, sources, working_hashes = _verified_sources(mbgm_root)
        if any(name == "mbgm" or name.startswith("mbgm.") for name in sys.modules):
            raise RuntimeError("Unverified global mbgm import cache exists; use a clean process.")
        candidate = _VerifiedImporter(root, sources)
        importer = _IMPORTERS.get(candidate.namespace)
        if importer is None:
            if any(name == candidate.namespace or name.startswith(candidate.namespace + ".") for name in sys.modules):
                raise RuntimeError("Unverified private MBGM import cache exists.")
            importer = candidate
            _IMPORTERS[importer.namespace] = importer
        elif importer.root != root or importer.identity != candidate.identity:
            raise RuntimeError("MBGM import cache identity differs from verified source bytes.")
        for name in sources:
            private = importer._private(name)
            if private in sys.modules:
                importer._check_cached(name, sys.modules[private])
        encoder = importer.load("mbgm.MaskModel").MBGM1DEncoder
        provenance = {
            "mbgm_commit": MBGM_COMMIT,
            "mbgm_root": str(root),
            "mbgm_dependency_sha256": {path: _sha256(data) for path, data in sorted(sources.values())},
            "mbgm_working_dependency_sha256": working_hashes,
            "mbgm_source_representation": "pinned_git_blob_execution+approved_working_fingerprints+lineending-only_difference",
            "mbgm_verification": "AST module/class-execution closure; deferred imports excluded and runtime local-import whitelist enforced; approved working fingerprints and line-ending equivalence checked before pinned blob execution",
            "external_dependencies": {"python": sys.version, "torch": str(torch.__version__),
                                      "numpy": np.__version__, "torch_cuda_build": torch.version.cuda},
        }
        return encoder, provenance


class HUSTE1Model(nn.Module):
    """Independent physical encoders followed by a six-class linear head."""

    def __init__(self, model_type: str, encoder_class, provenance: dict):
        super().__init__()
        self.model_type = model_type
        self.provenance = provenance
        self.vibration_encoder = None
        self.acoustic_encoder = None
        width = 89 if model_type == "VA" else 128
        if model_type in {"VIB", "VA"}:
            self.vibration_encoder = encoder_class(3, hidden_dim=width, out_dim=512,
                                                  encoder_mode="time_only", normalization_mode="none")
        if model_type in {"ACOUSTIC", "VA"}:
            self.acoustic_encoder = encoder_class(1, hidden_dim=width, out_dim=512,
                                                 encoder_mode="time_only", normalization_mode="none")
        for encoder in (self.vibration_encoder, self.acoustic_encoder):
            if encoder is not None:
                encoder.freq_net.requires_grad_(False)
        self.head = nn.Linear(1024 if model_type == "VA" else 512, 6)
        self.provenance = {**provenance, "model_type": model_type, "encoder_hidden_dim": width,
                           "encoder_mode": "time_only", "normalization_mode": "none",
                           "branch_output_features": 512, "class_count": 6,
                           "inactive_frequency_parameters_frozen": True}
        parameter_report(self)

    @staticmethod
    def _input(value, channels, name):
        if (not isinstance(value, torch.Tensor) or value.ndim != 3 or value.shape[0] < 1
                or tuple(value.shape[1:]) != (channels, 2048)):
            raise ValueError(f"{name} must have shape [B,{channels},2048].")
        if value.dtype != torch.float32:
            raise ValueError(f"{name} must be normalized float32 input.")
        return value

    def forward(self, vibration, acoustic=None):
        if self.model_type == "VIB":
            feature = self.vibration_encoder(self._input(vibration, 3, "vibration"))
        elif self.model_type == "ACOUSTIC":
            signal = vibration if acoustic is None else acoustic
            feature = self.acoustic_encoder(self._input(signal, 1, "acoustic"))
        else:
            vibration = self._input(vibration, 3, "vibration")
            acoustic = self._input(acoustic, 1, "acoustic")
            if vibration.shape[0] != acoustic.shape[0] or vibration.device != acoustic.device:
                raise ValueError("Paired modalities must have the same batch size and device.")
            feature = torch.cat((self.vibration_encoder(vibration), self.acoustic_encoder(acoustic)), dim=1)
        return self.head(feature)

    def trainable_parameters(self) -> Iterator[nn.Parameter]:
        return trainable_parameters(self)

    def parameter_report(self) -> dict:
        return parameter_report(self)


def trainable_parameters(model: nn.Module) -> Iterator[nn.Parameter]:
    """Return only parameters explicitly participating in HUST E1 training."""
    return (parameter for parameter in model.parameters() if parameter.requires_grad)


def parameter_report(model: HUSTE1Model) -> dict:
    def counts(module):
        parameters = list(module.parameters()) if module is not None else []
        registered = sum(value.numel() for value in parameters)
        trainable = sum(value.numel() for value in parameters if value.requires_grad)
        return {"registered": registered, "trainable": trainable, "frozen": registered - trainable}

    result = counts(model)
    result.update({"model_type": model.model_type, "active": result["trainable"],
                   "effective": result["trainable"],
                   "expected_active": EXPECTED_ACTIVE_PARAMETERS[model.model_type],
                   "vibration_encoder": counts(model.vibration_encoder),
                   "acoustic_encoder": counts(model.acoustic_encoder), "head": counts(model.head)})
    if result["active"] != result["expected_active"]:
        raise RuntimeError(f"HUST {model.model_type} effective parameter count differs from the audited model: {result}")
    for name, parameter in model.named_parameters():
        if (".freq_net." in name) == parameter.requires_grad:
            raise RuntimeError(f"Unexpected HUST trainability for parameter: {name}")
    return result


def build_model(model_type: str, mbgm_root: str | Path) -> HUSTE1Model:
    """Verify source lineage first, then initialize one independent E1 model."""
    if model_type not in EXPECTED_ACTIVE_PARAMETERS:
        raise ValueError("model_type must be VIB, ACOUSTIC, or VA.")
    encoder, provenance = _load_encoder(mbgm_root)
    return HUSTE1Model(model_type, encoder, provenance)
