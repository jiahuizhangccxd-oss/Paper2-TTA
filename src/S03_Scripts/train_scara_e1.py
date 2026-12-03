"""Run one SCARA E1-3 modality and seed or prepare its isolated manifest."""

import argparse
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare-manifest", help="Copy the verified Batch 1/2 prefix only")
    prepare.add_argument("--full-manifest", type=Path, required=True)
    prepare.add_argument("--output", type=Path, required=True)

    train = commands.add_parser("train", help="Train one main-branch model and seed")
    train.add_argument("--modality", choices=("vib", "elec"), required=True)
    train.add_argument("--config", dest="config_path", type=Path, required=True)
    train.add_argument("--data-root", type=Path, required=True)
    train.add_argument("--split-manifest", type=Path, required=True, help="Prepared Batch 1/2 manifest")
    train.add_argument("--normalization-stats", type=Path, required=True)
    train.add_argument("--run-output", type=Path, required=True)
    train.add_argument("--seed", type=int, choices=range(5), required=True)
    train.add_argument("--device", default="cpu", help="CPU or an explicit CUDA device such as cuda:0")
    args = vars(parser.parse_args(argv))
    if args.pop("command") == "prepare-manifest":
        from src.S01_Package.scara_e1_training_data import prepare_split_manifest

        digest = prepare_split_manifest(**args)
        print(f"Batch 1/2 manifest SHA256 {digest}")
    else:
        from src.S01_Package.scara_e1_training import train_single_modality

        result = train_single_modality(**args)
        print(f"Completed {result['completed_epochs']} epochs. Outputs: {result['output_directory']}")


if __name__ == "__main__":
    main()
