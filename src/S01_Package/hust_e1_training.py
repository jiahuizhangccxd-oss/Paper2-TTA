"""Source-only HUST training; target and source-holdout inputs are not accepted."""

import csv
import hashlib
import json
import os
import platform
import random
import subprocess
import tempfile
import threading
import zipfile
from contextlib import contextmanager
from fractions import Fraction
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from .scara_e1_training import EarlyStopping
from . import hust_e1_data as data
from .hust_e1_models import build_model, trainable_parameters


CONFIG_PATH = Path(__file__).resolve().parents[1] / "S02_Configs/hust_e1_v0_1.json"


def numerical_settings():
    return {"cublas_workspace_config": os.environ.get("CUBLAS_WORKSPACE_CONFIG"),
            "cudnn_deterministic": torch.backends.cudnn.deterministic,
            "cudnn_benchmark": torch.backends.cudnn.benchmark,
            "cudnn_allow_tf32": torch.backends.cudnn.allow_tf32,
            "matmul_allow_tf32": torch.backends.cuda.matmul.allow_tf32,
            "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
            "deterministic_warn_only": torch.is_deterministic_algorithms_warn_only_enabled(),
            "autocast": torch.is_autocast_enabled(), "dtype": "float32"}


def configure_numerics(seed=None):
    if torch.cuda.is_initialized() and os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
        raise RuntimeError("CUDA was initialized before the required cuBLAS workspace setting")
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.use_deterministic_algorithms(True)
    if seed is not None:
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    return numerical_settings()


def seed_everything(seed):
    configure_numerics(seed)
    return torch.Generator().manual_seed(seed)


def _assert_numerics():
    settings = numerical_settings()
    if (settings["cublas_workspace_config"] != ":4096:8" or not settings["cudnn_deterministic"]
            or settings["cudnn_benchmark"] or settings["cudnn_allow_tf32"] or settings["matmul_allow_tf32"]
            or not settings["deterministic_algorithms"] or settings["deterministic_warn_only"] or settings["autocast"]):
        raise RuntimeError("Strict FP32/deterministic settings changed")


def capture_rng_state():
    state = np.random.get_state()
    return {"python": random.getstate(), "numpy": [state[0], state[1].tolist(), *state[2:]],
            "torch_cpu": torch.get_rng_state(),
            "torch_cuda": torch.cuda.get_rng_state_all() if torch.cuda.is_available() else []}


def restore_rng_state(state):
    random.setstate(state["python"])
    value = state["numpy"]
    np.random.set_state((value[0], np.asarray(value[1], dtype=np.uint32), *value[2:]))
    torch.set_rng_state(state["torch_cpu"].cpu())
    if state["torch_cuda"]:
        if not torch.cuda.is_available() or len(state["torch_cuda"]) != torch.cuda.device_count():
            raise ValueError("CUDA RNG device count differs")
        torch.cuda.set_rng_state_all([value.cpu() for value in state["torch_cuda"]])


def load_config(path):
    path = Path(path).absolute()
    if (path.suffix.lower() != '.json' or not path.is_file() or path.is_symlink()
            or path.resolve(strict=True) != path or path.stat().st_nlink != 1):
        raise ValueError('Configuration must be a canonical, unaliased JSON file')
    configure_numerics()
    payload = path.read_bytes()
    config = json.loads(payload)
    if config != json.loads(CONFIG_PATH.read_bytes()):
        raise ValueError("Configuration differs from the locked HUST-E1 v0.1 settings")
    if torch.__version__.split("+")[0] != "2.4.1":
        raise RuntimeError("Optimizer defaults require the audited PyTorch 2.4.1")
    return config, hashlib.sha256(payload).hexdigest()


class EpochSelection(EarlyStopping):
    """Count stale epochs from epoch 1; minimum epochs gates stopping only."""

    def __init__(self, min_epochs=20, patience=20):
        super().__init__(patience)
        self.min_epochs = min_epochs

    def stop_after(self, epoch):
        return epoch >= self.min_epochs and self.should_stop


def epoch_order(count, source_frequency, fold, seed, epoch):
    # A separate generator prevents model initialization from changing sample order.
    if source_frequency not in (5, 10, 20, 30) or fold not in range(1, 6) or seed not in range(5) or epoch < 1:
        raise ValueError("Invalid source/fold/seed/epoch")
    key = f"HUST-E1:{source_frequency}:{fold}:{seed}:{epoch}".encode()
    local_seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "little") % (2**63)
    return torch.randperm(count, generator=torch.Generator().manual_seed(local_seed)).tolist()


def make_optimizer(model, config):
    settings = dict(config["optimizer"])
    if settings.pop("name") != "SGD":
        raise ValueError("Only SGD is permitted")
    return torch.optim.SGD(trainable_parameters(model), **settings)


def run_epoch(model, loader, device, optimizer=None):
    _assert_numerics()
    training = optimizer is not None
    model.train(training)
    confusion = torch.zeros(6, 6, dtype=torch.int64)
    loss_sum, updates, seen = 0.0, 0, 0
    criterion = nn.CrossEntropyLoss()
    with torch.enable_grad() if training else torch.no_grad():
        for batch in loader:
            labels = batch["label"].to(device, dtype=torch.long)
            if labels.ndim != 1 or ((labels < 0) | (labels > 5)).any():
                raise ValueError("Expected class labels 0..5")
            if training:
                optimizer.zero_grad(set_to_none=True)
            logits = model(batch["vibration"].to(device), batch["acoustic"].to(device))
            if logits.shape != (len(labels), 6) or not torch.isfinite(logits).all():
                raise ValueError("Invalid six-class logits")
            loss = criterion(logits, labels)
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite loss")
            if training:
                loss.backward()
                if any(p.grad is not None and not torch.isfinite(p.grad).all() for p in model.parameters()):
                    raise ValueError("Nonfinite gradient")
                optimizer.step()
                if any(not torch.isfinite(p).all() for p in model.parameters()):
                    raise ValueError("Nonfinite updated parameter")
                updates += 1
            prediction = logits.detach().argmax(1)
            confusion += torch.bincount((labels * 6 + prediction).cpu(), minlength=36).reshape(6, 6)
            loss_sum += float(loss.detach()) * len(labels)
            seen += len(labels)
    totals, correct = confusion.sum(1).tolist(), confusion.diag().tolist()
    if not seen or min(totals) == 0:
        raise ValueError("A complete epoch must contain every class")
    recalls = [hit / total for hit, total in zip(correct, totals)]
    return {"loss": loss_sum / seen, "macro_recall": sum(recalls) / 6,
            "class_recalls": recalls, "correct": correct, "totals": totals,
            "confusion_matrix": confusion.tolist(), "updates": updates, "windows": seen}


def _append_csv(path, record):
    path = Path(path)
    exists = path.exists()
    if exists:
        with path.open(newline="", encoding="utf-8") as stream:
            if next(csv.reader(stream), []) != list(record):
                raise ValueError("Existing log schema differs")
    with path.open("a", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(record))
        if not exists:
            writer.writeheader()
        writer.writerow(record)


def _cpu_tree(value):
    if isinstance(value, torch.Tensor):
        return value.detach().cpu().clone()
    if isinstance(value, dict):
        return {key: _cpu_tree(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_cpu_tree(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_cpu_tree(item) for item in value)
    return value


def _atomic_write(path, writer):
    path = Path(path)
    descriptor, temporary = tempfile.mkstemp(prefix='.' + path.name + '-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(descriptor, 'wb') as stream:
            writer(stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def save_checkpoint(path, checkpoint):
    """An interrupted serialization never replaces the previous valid checkpoint."""
    _atomic_write(path, lambda stream: torch.save(checkpoint, stream))


def make_checkpoint(*, model, optimizer, selection, epoch, updates, metadata, development,
                    best_development, epoch_record, epoch_records=None):
    if updates != epoch * 18 or selection.best_score is None:
        raise ValueError('Only complete epochs may be checkpointed')
    score = Fraction(selection.best_score)
    return {**metadata, 'schema': 'HUST-E1-checkpoint-v1', 'checkpoint_kind': 'last',
            'model_state_dict': _cpu_tree(model.state_dict()),
            'optimizer_state_dict': _cpu_tree(optimizer.state_dict()),
            'epoch': epoch, 'completed_epoch': epoch, 'optimizer_updates': updates,
            'total_update_count': updates, 'random_seed': metadata['seed'],
            'best_epoch': selection.best_epoch, 'best_metric': float(score),
            'best_metric_fraction': [score.numerator, score.denominator],
            'stale_epochs': selection.stale_epochs, 'development': development,
            'best_development': best_development, 'model_provenance': model.provenance,
            'mbgm_commit': model.provenance.get('mbgm_commit'),
            'mbgm_execution_sha256': model.provenance.get('mbgm_dependency_sha256'),
            'source_data_manifest_sha256': metadata['source_data_manifest_sha256'],
            'rng_state': capture_rng_state(), 'numerical_settings': numerical_settings(),
            'epoch_order_sha256': epoch_record.get('epoch_order_sha256',
                hashlib.sha256(np.asarray(epoch_order(288, metadata['source_frequency'], metadata['fold'],
                    metadata['seed'], epoch), dtype='<i8').tobytes()).hexdigest()),
            'epoch_order_rule': 'HUST-E1:source_frequency:fold:seed:epoch; independent torch.Generator',
            'epoch_record': epoch_record, 'epoch_records': list(epoch_records or [epoch_record])}


def _validate_optimizer(state, config):
    expected = {key: value for key, value in config['optimizer'].items() if key != 'name'}
    for group in state.get('param_groups', []):
        if any(group.get(key) != value for key, value in expected.items()):
            raise ValueError('Checkpoint SGD settings differ')
    if not state.get('param_groups'):
        raise ValueError('Checkpoint optimizer state is missing')
    for entry in state.get('state', {}).values():
        for value in entry.values():
            if isinstance(value, torch.Tensor) and not torch.isfinite(value).all():
                raise ValueError('Nonfinite optimizer state')


def restore_checkpoint(path, model, optimizer, expected_sha256, *, expected_metadata=None,
                       selection=None, restore_rng=False, require_last=False):
    path = Path(path)
    if data.sha256(path) != expected_sha256:
        raise ValueError('Checkpoint SHA256 mismatch')
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('Checkpoint ZIP CRC mismatch')
    checkpoint = torch.load(path, map_location='cpu', weights_only=True)
    if checkpoint['model_type'] != model.model_type or checkpoint['model_provenance'] != model.provenance:
        raise ValueError('Checkpoint model identity mismatch')
    if checkpoint['optimizer_updates'] != 18 * checkpoint['epoch']:
        raise ValueError('Checkpoint contains an incomplete epoch')
    config = json.loads(CONFIG_PATH.read_bytes())
    _validate_optimizer(checkpoint['optimizer_state_dict'], config)
    if require_last and checkpoint.get('checkpoint_kind') != 'last':
        raise ValueError('Only last.pt can resume training')
    if expected_metadata is not None:
        for key in ('training_id', 'model_type', 'source_frequency', 'fold', 'seed', 'config_sha256',
                    'normalization_sha256', 'source_data_manifest_sha256', 'git_commit', 'code_sha256', 'lineage'):
            if checkpoint.get(key) != expected_metadata.get(key):
                raise ValueError('Resume identity differs: ' + key)
        if checkpoint.get('completed_epoch') != checkpoint['epoch'] or checkpoint.get('total_update_count') != checkpoint['optimizer_updates']:
            raise ValueError('Resume progress aliases differ')
        if checkpoint.get('random_seed') != expected_metadata['seed']:
            raise ValueError('Resume random seed differs')
        if checkpoint.get('numerical_settings') != numerical_settings():
            raise ValueError('Resume numerical environment differs')
        if checkpoint.get('environment') != expected_metadata.get('environment'):
            raise ValueError('Resume software/device environment differs')
    for value in checkpoint['model_state_dict'].values():
        if not torch.isfinite(value).all():
            raise ValueError('Nonfinite checkpoint tensor')
    model.load_state_dict(checkpoint['model_state_dict'], strict=True)
    optimizer.load_state_dict(checkpoint['optimizer_state_dict'])
    if selection is not None:
        fraction = checkpoint['best_metric_fraction']
        selection.best_score = Fraction(*fraction)
        selection.best_epoch = checkpoint['best_epoch']
        selection.stale_epochs = checkpoint['stale_epochs']
        if (float(selection.best_score) != checkpoint['best_metric']
                or selection.stale_epochs != checkpoint['epoch'] - selection.best_epoch):
            raise ValueError('Resume early-stopping state differs')
    if restore_rng:
        restore_rng_state(checkpoint['rng_state'])
    return checkpoint


def _code_identity():
    repo = Path(__file__).resolve().parents[2]
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    paths = list(Path(__file__).parent.glob("hust_e1_*.py"))
    paths += [Path(__file__).parent / "scara_e1_training.py", Path(__file__).parent / "scara_e1_training_data.py",
              repo / "src/S03_Scripts/hust_e1.py",
              repo / "src/S04_Tests/test_hust_e1.py"]
    return {"git_commit": commit, "code_sha256": {
        path.relative_to(repo).as_posix(): data.sha256(path) for path in paths}}


def _environment(device):
    gpu = str(device).startswith('cuda')
    driver = None
    if gpu:
        command = subprocess.run(['nvidia-smi', '--query-gpu=driver_version', '--format=csv,noheader'],
                                 capture_output=True, text=True, check=True)
        driver = command.stdout.strip().splitlines()[0]
    return {'python': platform.python_version(), 'numpy': np.__version__,
            'pytorch': str(torch.__version__), 'cuda': torch.version.cuda,
            'cudnn_version': torch.backends.cudnn.version(), 'device': str(device),
            'cuda_device': torch.cuda.get_device_name(device) if gpu else None,
            'driver': driver, 'numeric_settings': numerical_settings(),
            'determinism_limit': 'Exact equality is validated on this environment, not guaranteed across versions/hardware.'}


def _sync_csv(path, task_id, records):
    path = Path(path)
    if not records:
        return
    fields = list(records[0])
    other = []
    if path.exists():
        with path.open(newline='', encoding='utf-8') as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != fields:
                raise ValueError('Existing unified log schema differs')
            other = [row for row in reader if row['training_id'] != task_id]
    import io
    text = io.StringIO(newline='')
    writer = csv.DictWriter(text, fieldnames=fields)
    writer.writeheader(); writer.writerows(other); writer.writerows(records)
    payload = text.getvalue().encode('utf-8')
    _atomic_write(path, lambda stream: stream.write(payload))


_RUN_LOCKS = {}


@contextmanager
def _serial_lock(root):
    """OS file locks are released on process death; an old lock file is reusable."""
    root = Path(root).resolve()
    owner = threading.get_ident()
    if root in _RUN_LOCKS and _RUN_LOCKS[root] == owner:
        yield
        return
    root.mkdir(parents=True, exist_ok=True)
    path = root / '.training.lock'
    stream = path.open('a+b')
    acquired = False
    try:
        stream.seek(0)
        if stream.read(1) == b'':
            stream.write(b'0'); stream.flush()
        stream.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        acquired = True
        _RUN_LOCKS[root] = owner
        yield
    finally:
        if acquired:
            _RUN_LOCKS.pop(root, None)
            stream.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
        stream.close()
        # Keep the inode stable: unlinking after unlock races a new lock owner.
        # The run's small lock file is reusable after either clean exit or crash.


def _check_root(run_root):
    root = Path(run_root).resolve()
    repo = Path(__file__).resolve().parents[2]
    if root == repo or repo in root.parents:
        raise ValueError('Experimental outputs must be outside the Git repository')
    return root


def _row(task_id, epoch, train, dev, selection, cumulative, order):
    record = {'training_id': task_id, 'epoch': epoch, 'train_loss': train['loss'],
              'train_macro_recall': train['macro_recall'], 'development_macro_recall': dev['macro_recall'],
              'optimizer_updates': train['updates'], 'cumulative_updates': cumulative,
              'learning_rate': .001, 'best_epoch': selection.best_epoch,
              'stale_epochs': selection.stale_epochs,
              'epoch_order_sha256': hashlib.sha256(np.asarray(order, dtype='<i8').tobytes()).hexdigest()}
    record.update({f'{role}_recall_{c}': result['class_recalls'][c]
                   for role, result in (('train', train), ('development', dev)) for c in range(6)})
    return record


def _is_complete(checkpoint, rule):
    return checkpoint['epoch'] == rule['max_epochs'] or (
        checkpoint['epoch'] >= rule['min_epochs'] and checkpoint['stale_epochs'] >= rule['patience'])


def _repair_best(output, checkpoint):
    best_path = output / 'best.pt'
    if checkpoint['best_epoch'] == checkpoint['epoch']:
        # last is the commit point. It can repair an interrupted following best write.
        best = {**checkpoint, 'checkpoint_kind': 'best'}
        if not best_path.exists():
            save_checkpoint(best_path, best)
        else:
            try:
                with zipfile.ZipFile(best_path) as archive:
                    if archive.testzip() is not None:
                        raise ValueError('Best checkpoint ZIP CRC mismatch')
                current = torch.load(best_path, map_location='cpu', weights_only=True)
            except Exception:
                current = None
            if current is None or current.get('epoch') != checkpoint['best_epoch']:
                save_checkpoint(best_path, best)
    if not best_path.exists():
        raise ValueError('The committed last checkpoint has no recoverable best checkpoint')
    with zipfile.ZipFile(best_path) as archive:
        if archive.testzip() is not None:
            raise ValueError('Best checkpoint ZIP CRC mismatch')
    best = torch.load(best_path, map_location='cpu', weights_only=True)
    for key in ('training_id', 'config_sha256', 'normalization_sha256', 'source_data_manifest_sha256',
                'best_epoch', 'best_metric_fraction', 'model_provenance', 'git_commit', 'code_sha256'):
        if best.get(key) != checkpoint.get(key):
            raise ValueError('Best checkpoint differs from committed last: ' + key)
    if best['epoch'] != checkpoint['best_epoch'] or best.get('checkpoint_kind') != 'best':
        raise ValueError('Best checkpoint epoch/kind differs')
    for value in best['model_state_dict'].values():
        if not torch.isfinite(value).all():
            raise ValueError('Nonfinite best checkpoint tensor')
    return best


def _summary(root, output, checkpoint, rule, skipped=False):
    result = {'training_id': checkpoint['training_id'], 'epochs': checkpoint['epoch'],
              'optimizer_updates': checkpoint['optimizer_updates'], 'best_epoch': checkpoint['best_epoch'],
              'best_development_macro_recall': checkpoint['best_metric'],
              'early_stopped': checkpoint['epoch'] < rule['max_epochs'],
              'config_sha256': checkpoint['config_sha256'], 'normalization_sha256': checkpoint['normalization_sha256'],
              'source_data_manifest_sha256': checkpoint['source_data_manifest_sha256'],
              'best_sha256': data.sha256(output / 'best.pt'), 'last_sha256': data.sha256(output / 'last.pt')}
    _sync_csv(root / 'training_summary.csv', checkpoint['training_id'], [result])
    return {**result, 'skipped_completed': skipped}


def _validate_completed_hashes(root, output, task_id):
    path = root / 'training_summary.csv'
    if not path.exists():
        return
    with path.open(newline='', encoding='utf-8') as stream:
        rows = [row for row in csv.DictReader(stream) if row.get('training_id') == task_id]
    if len(rows) > 1:
        raise ValueError('Duplicate completed task summary')
    if rows:
        for kind in ('best', 'last'):
            if data.sha256(output / (kind + '.pt')) != rows[0][kind + '_sha256']:
                raise ValueError('Completed checkpoint SHA256 differs: ' + kind)


def train_task(*, model_type, source_frequency, fold, seed, config_path,
               training_bundle, normalization_path, run_root, mbgm_root, device='cpu', resume=False,
               expected_bundle_sha256=None, expected_normalization_sha256=None):
    """One source task; resume is last.pt only, at a committed complete epoch."""
    from .hust_e1_inference import training_id
    task_id = training_id(source_frequency, fold, model_type, seed)
    request_identity = {'expected_source_frequency': source_frequency, 'expected_fold': fold,
                        'expected_training_id': task_id, 'expected_model_type': model_type,
                        'expected_seed': seed}
    # Bind the requested task before touching run state, RNG, model, or signal bytes.
    preflight = data.preflight_training_bundle(
        training_bundle, normalization_path, **request_identity,
        expected_bundle_sha256=expected_bundle_sha256,
        expected_normalization_sha256=expected_normalization_sha256)
    norm_hash = preflight['normalization_sha256']
    bundle_hash = preflight['bundle_sha256']
    config, config_hash = load_config(config_path)
    root = _check_root(run_root)
    if root not in Path(normalization_path).resolve().parents:
        raise ValueError('Frozen normalization must be inside the shared run directory')
    with _serial_lock(root):
        protocol = root / 'protocol.json'
        if protocol.exists():
            if data.sha256(protocol) != config_hash:
                raise ValueError('Run configuration changed')
        else:
            _atomic_write(protocol, lambda stream: stream.write(Path(config_path).read_bytes()))
        output = root / 'checkpoints' / task_id
        if output.exists() and not resume:
            raise ValueError('Existing task requires explicit last.pt resume')
        if resume and not (output / 'last.pt').is_file():
            raise ValueError('No complete last.pt exists to resume; partial tasks are not overwritten')
        if resume:
            _validate_completed_hashes(root, output, task_id)
        seed_everything(seed)
        model = build_model(model_type, mbgm_root).to(device)
        optimizer = make_optimizer(model, config)
        identity = _code_identity()
        lineage = None
        # Completed task checks do not load the signal arrays again.
        if resume:
            previous = torch.load(output / 'last.pt', map_location='cpu', weights_only=True)
            lineage = previous.get('lineage')
            if (not isinstance(lineage, dict) or lineage.get('bundle_sha256') != bundle_hash
                    or lineage.get('normalization_sha256') != norm_hash):
                raise ValueError('Resume data manifest or normalization differs')
        metadata = {'training_id': task_id, 'model_type': model_type, 'source_frequency': source_frequency,
                    'fold': fold, 'seed': seed, 'config_sha256': config_hash, 'normalization_sha256': norm_hash,
                    'source_data_manifest_sha256': bundle_hash, 'lineage': lineage,
                    **identity, 'environment': _environment(device)}
        rule = config['training']
        selection, start, cumulative, best, records = EpochSelection(rule['min_epochs'], rule['patience']), 1, 0, None, []
        if resume:
            checkpoint = restore_checkpoint(output / 'last.pt', model, optimizer, data.sha256(output / 'last.pt'),
                expected_metadata=metadata, selection=selection, restore_rng=False, require_last=True)
            _repair_best(output, checkpoint)
            records = checkpoint['epoch_records']
            _sync_csv(root / 'epoch_metrics.csv', task_id, records)
            if _is_complete(checkpoint, rule):
                return _summary(root, output, checkpoint, rule, skipped=True)
            start, cumulative, best = checkpoint['epoch'] + 1, checkpoint['optimizer_updates'], checkpoint['best_development']
        source, development, loaded_lineage = data.load_training_bundle(
            training_bundle, normalization_path, **request_identity,
            expected_bundle_sha256=bundle_hash, expected_normalization_sha256=norm_hash)
        if (loaded_lineage['source_frequency_hz'] != source_frequency or loaded_lineage['fold'] != fold
                or loaded_lineage['bundle_sha256'] != bundle_hash or loaded_lineage['normalization_sha256'] != norm_hash
                or len(source) != 288 or len(development) != 96):
            raise ValueError('Source bundle identity/count mismatch')
        if resume and loaded_lineage != lineage:
            raise ValueError('Resume source data lineage differs')
        metadata['lineage'] = loaded_lineage
        if not resume:
            output.mkdir(parents=True, exist_ok=False)
        else:
            # Model/data loading may consume RNG; restore immediately before the next epoch.
            restore_rng_state(checkpoint['rng_state'])
        for epoch in range(start, rule['max_epochs'] + 1):
            if data.sha256(normalization_path) != norm_hash or data.sha256(config_path) != config_hash:
                raise ValueError('Frozen normalization or configuration changed during training')
            order = epoch_order(288, source_frequency, fold, seed, epoch)
            loader = DataLoader(source, batch_size=16, sampler=order, drop_last=False, num_workers=0,
                                generator=torch.Generator().manual_seed(seed + epoch * 2))
            dev_loader = DataLoader(development, batch_size=16, shuffle=False, drop_last=False, num_workers=0,
                                    generator=torch.Generator().manual_seed(seed + epoch * 2 + 1))
            train = run_epoch(model, loader, torch.device(device), optimizer)
            if train['updates'] != 18 or train['windows'] != 288:
                raise RuntimeError('Incomplete source epoch')
            cumulative += 18
            dev = run_epoch(model, dev_loader, torch.device(device))
            score = sum(Fraction(h, n) for h, n in zip(dev['correct'], dev['totals'])) / 6
            improved = selection.observe(epoch, score)
            if improved:
                best = dev
            record = _row(task_id, epoch, train, dev, selection, cumulative, order)
            records.append(record)
            checkpoint = make_checkpoint(model=model, optimizer=optimizer, selection=selection, epoch=epoch,
                updates=cumulative, metadata=metadata, development=dev, best_development=best,
                epoch_record=record, epoch_records=records)
            # Atomic last is the epoch commit point, before best/log updates.
            save_checkpoint(output / 'last.pt', checkpoint)
            if improved:
                save_checkpoint(output / 'best.pt', {**checkpoint, 'checkpoint_kind': 'best'})
            _sync_csv(root / 'epoch_metrics.csv', task_id, records)
            if selection.stop_after(epoch):
                break
        _repair_best(output, checkpoint)
        return _summary(root, output, checkpoint, rule)


def run_serial_tasks(*, config_path, run_root, mbgm_root, bundle_resolver, device='cuda'):
    """Execute the fixed plan once, validating/skipping or resuming each task serially."""
    from .hust_e1_inference import expected_training_tasks
    root = _check_root(run_root)
    configure_numerics()
    results = []
    with _serial_lock(root):
        for identity in expected_training_tasks():
            inputs = bundle_resolver(identity)
            output = root / 'checkpoints' / identity['training_id']
            if output.exists() and not (output / 'last.pt').is_file():
                raise ValueError('Incomplete task has no complete epoch checkpoint: ' + identity['training_id'])
            result = train_task(model_type=identity['model_type'], source_frequency=identity['source_frequency'],
                fold=identity['fold'], seed=identity['seed'], config_path=config_path,
                training_bundle=inputs['training_bundle'], normalization_path=inputs['normalization_path'],
                run_root=root, mbgm_root=mbgm_root, device=device, resume=output.exists(),
                expected_bundle_sha256=inputs.get('expected_bundle_sha256'),
                expected_normalization_sha256=inputs.get('expected_normalization_sha256'))
            results.append(result)
            import gc
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
    return results
