#!/usr/bin/env bash
# Download Cook-Hougardy-Petrich "Vertices of the Subtour Polytope" files (bonndata, doi:10.60507/FK2/JK95PC,
# CC BY 4.0, dataset version 3.0 released 2026-09-08) and check the MD5 sums published in the Dataverse metadata.
# Usage: ./fetch_data.sh <target_dir>      (n <= 10 files are already in ./data)
set -euo pipefail
T=${1:-data_big}; mkdir -p "$T"; cd "$T"
get() { curl -sS -L -o "$2" "https://bonndata.uni-bonn.de/api/access/datafile/$1"; echo "$3  $2" | md5sum -c -; }
get 16106 vertices11.txt               5f2671ad627bb0c2e0f24c957357bb59
get 16121 vertices12.txt               48f09f23fe2c67c09548d7eb4603a733
get 16137 half_integral_vertices11.txt 98b02ec16f940b5641d3439a04749de4
get 16139 half_integral_vertices12.txt 1079c232f3d09fcc1545023ff24dcb1b
get 16138 half_integral_vertices13.txt cfbdefd1d097891e63f97b2e59731890
get 16145 half_integral_vertices14.txt 9f3b639b187ad11c356b0b2f9a7f3da5
# larger files (7z): vertices13.7z id 54718 (21.5 MB), vertices14.7z id 54719 (438 MB),
# half_integral_vertices15.7z id 58659 (16.6 MB), ..16.7z id 58658 (114 MB), ..17.7z id 58655 (404 MB),
# ..18.7z id 58656 (2.9 GB); vertices15.7z 8.4 GB; vertices16.7z.001-.007 about 133 GB in total.
