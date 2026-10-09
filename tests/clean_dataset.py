import sys
from pathlib import Path

# Add project root
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))


from pathlib import Path
import traceback

import pandas as pd

from src.dataset.dataset_cleaner import DatasetCleaner


def main():

    cleaner = DatasetCleaner()

    csv_folder = Path("data/csv")
    output_folder = Path("data/clean")
    dataset_folder = Path("data/dataset")

    output_folder.mkdir(parents=True, exist_ok=True)
    dataset_folder.mkdir(parents=True, exist_ok=True)

    all_frames = []

    processed = 0
    failed = 0

    for csv_file in sorted(csv_folder.glob("*.csv")):

        print("\n" + "=" * 80)
        print(f"Processing : {csv_file.name}")

        try:

            # Read file once
            df = pd.read_csv(csv_file)

            print("Columns:")
            print(df.columns.tolist())

            # Add contract_name if missing
            if "contract_name" not in df.columns:

                contract_name = csv_file.stem.replace("_Clauses", "")

                df["contract_name"] = contract_name

                print(f"Added contract_name = {contract_name}")

                # Save temporary change
                df.to_csv(csv_file, index=False, encoding="utf-8-sig")

            # Run cleaner
            cleaned = cleaner.clean(csv_file)

            output_path = output_folder / csv_file.name

            cleaned.to_csv(
                output_path,
                index=False,
                encoding="utf-8-sig"
            )

            print(f"Saved -> {output_path}")
            print(f"Rows after cleaning : {len(cleaned)}")

            processed += 1
            all_frames.append(cleaned)

        except Exception as e:

            failed += 1

            print("\nERROR")
            print(csv_file.name)
            print(e)

            traceback.print_exc()

            continue

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)

    print(f"Processed : {processed}")
    print(f"Failed    : {failed}")

    if all_frames:

        master = pd.concat(all_frames, ignore_index=True)

        master_path = (
            dataset_folder /
            "Construction_Contracts_Clean.csv"
        )

        master.to_csv(
            master_path,
            index=False,
            encoding="utf-8-sig"
        )

        print(f"\nMaster dataset saved to:\n{master_path}")
        print(f"Total rows : {len(master)}")


if __name__ == "__main__":
    main()