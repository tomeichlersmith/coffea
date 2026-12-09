from pathlib import Path
import uproot
import awkward as ak


def merge(
    input_directory,
    output_prefix,
    *,
    min_chunk_size = 2000000000
):
    i_merged = 0
    total_bytes = 0
    chunks = []
    for filepath in Path(input_directory).iterdir():
        if filepath.suffix != '.root':
            continue
        with uproot.open(filepath) as f:
            chunks.append(f["Events"].arrays())
            total_bytes += chunks[-1].nbytes
        if total_bytes > min_chunk_size:
            output_filepath = f'{output_prefix}_chunk_{i_merged}.root')
            with uproot.recreate(output_filepath) as fout:
                merged = ak.concatenate(chunks)
                print('merged:', merged.nbytes, 'into', output_filepath)
                fout["Events"] = merged
            i_merged += 1
            chunks = []
            total_bytes = 0

    if len(chunks) > 0:
        output_filepath = f'{output_prefix}_chunk_{i_merged}.root')
        with uproot.recreate(output_filepath) as fout:
            merged = ak.concatenate(chunks)
            print('merged:', merged.nbytes, 'into', output_filepath)
            fout["Events"] = merged
        chunks = []
        total_bytes = 0


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("input_directory", help="directory of ROOT files to merge")
    parser.add_argument("output_prefix", help="prefix for output merged files")
    args = parser.parse_args()
    merge(**vars(args))


if __name__ == '__main__':
    main()
