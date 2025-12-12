import os
import zipfile
import tarfile
import gzip
import shutil
from pathlib import Path
from datetime import datetime
import csv
import tempfile

def is_archive(file_path):
    return any([
        file_path.endswith(".zip"),
        file_path.endswith(".tar"),
        file_path.endswith(".tar.gz"),
        file_path.endswith(".tgz"),
        file_path.endswith(".gz"),
    ])


def extract_zip(file_path, output_dir):
    with zipfile.ZipFile(file_path, 'r') as zip_ref:
        zip_ref.extractall(output_dir)

def extract_tar(file_path, output_dir):
    with tarfile.open(file_path, 'r:*') as tar_ref:
        tar_ref.extractall(output_dir, filter="data")

def extract_gz(file_path, output_dir):
    output_file = os.path.join(output_dir, os.path.basename(file_path).replace(".gz", ""))
    with gzip.open(file_path, 'rb') as f_in, open(output_file, 'wb') as f_out:
        shutil.copyfileobj(f_in, f_out)

def recursive_extract(input_file, final_output_root):
    start_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    temp_dir = tempfile.mkdtemp()

    archive_name = Path(input_file).stem
    output_folder = os.path.join(final_output_root, archive_name)
    os.makedirs(output_folder, exist_ok=True)

    try:
        # First extraction
        if input_file.endswith(".zip"):
            extract_zip(input_file, output_folder)

        elif input_file.endswith(".tar") or input_file.endswith(".tar.gz") or input_file.endswith(".tgz"):
            extract_tar(input_file, output_folder)

        elif input_file.endswith(".gz"):
            extract_gz(input_file, output_folder)

        # Recursively check extracted files
        while True:
            nested_found = False
            for root, _, files in os.walk(output_folder):
                for f in files:
                    nested_file = os.path.join(root, f)

                    if is_archive(nested_file):
                        nested_found = True
                        new_temp = os.path.join(root, f + "_extracted")
                        os.makedirs(new_temp, exist_ok=True)

                        # Extract nested archive
                        if nested_file.endswith(".zip"):
                            extract_zip(nested_file, new_temp)
                        elif nested_file.endswith(".tar") or nested_file.endswith(".tar.gz"):
                            extract_tar(nested_file, new_temp)
                        elif nested_file.endswith(".gz"):
                            extract_gz(nested_file, new_temp)

                        os.remove(nested_file)

            if not nested_found:
                break

        # Count extracted files
        count = sum(len(files) for _, _, files in os.walk(output_folder))

        status = "SUCCESS"

    except Exception as e:
        count = 0
        status = "FAILED"
        output_folder = str(e)

    return start_time, input_file, count, output_folder, status

def process_all(input_folder, output_folder, log_file):
    os.makedirs(output_folder, exist_ok=True)

    with open(log_file, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Start_Time", "File_Name", "Extracted_Count", "Output_Folder", "Status"])

        for file in os.listdir(input_folder):
            file_path = os.path.join(input_folder, file)

            if is_archive(file_path):
                result = recursive_extract(file_path, output_folder)
                writer.writerow(result)
                print(f"Processed: {file}")

input_folder = "Compression_Files"
output_folder = "Extracted_Output"
log_file = "extraction_log.csv"

process_all(input_folder, output_folder, log_file)
print("\nLOG GENERATED:", log_file)
print("OUTPUT STORED AT:", output_folder)
