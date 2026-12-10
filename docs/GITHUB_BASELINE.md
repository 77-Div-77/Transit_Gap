# GitHub baseline for the rerun

| Input | Verified identity | Use |
|---|---|---|
| Transit_Gap, main | 2eead3f68ca22cb3f8c8be16e8cfe51e3fc88f3f | Audited the 80 tracked files, including the team QGIS master, regional outputs and Kundalahalli material. |
| Attached BBBike GeoPackage | SHA-256 798706bf945e55ad7d23f28f7da06ae23fda3feb2b1cf3881563e3a4314330b5 | Primary street, crossing, barrier and OSM entrance input for the rerun. Its MD5 agrees with the checksum tracked under the BBBike extract folder. |
| Earlier team ZIP | Historical comparison | The earlier nested OSM archive contains the identical GeoPackage. Of the common tracked files, only the two Kundalahalli distance CSVs differed at the byte level. Both CSVs had identical headers and 561 parsed rows in each snapshot. |

Repository baseline [commit](https://github.com/77-Div-77/Transit_Gap/commit/2eead3f68ca22cb3f8c8be16e8cfe51e3fc88f3f).

The legacy master has 78 registered sources and three finished layouts. In the audited snapshot, 72 loaded. Six raw paths were unavailable. The original 368-ward results and Kundalahalli paired-stop work were inventoried as team evidence. The analysis project uses the 369-ward boundaries and dated transit feeds described in the source register. The raw OSM file is the attachment supplied by Divyanshu. The national population raster is represented by a lossless native-grid subset.

The two Kundalahalli CSVs compare two graph versions and are suitable for investigating topology sensitivity in the existing pilot. The corresponding stop IDs and routes require crosswalks before comparing them quantitatively with the newer GTFS and the rebuilt pedestrian graph.
