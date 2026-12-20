# Source products and reproducibility scope

Contains modified Copernicus Climate Change Service information (2026). The Copernicus and ECMWF source products are credited below. Aggregations, anomaly calculations and prediction results are derived research outputs; they are not official Copernicus products.

| Source | Product and reference |
| --- | --- |
| NASA LP DAAC | MOD13A3 v061 monthly NDVI, 1 km — https://doi.org/10.5067/MODIS/MOD13A3.061 |
| NASA LP DAAC | MCD12Q1 v061 annual land cover, 500 m — https://doi.org/10.5067/MODIS/MCD12Q1.061 |
| Copernicus / ECMWF | ERA5-Land monthly aggregated, Google Earth Engine catalog — https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_MONTHLY_AGGR ; Muñoz-Sabater et al. (2021), https://doi.org/10.5194/essd-13-4349-2021 |
| Copernicus Climate Change Service | Seasonal forecast monthly statistics on single levels — https://doi.org/10.24381/cds.68dd14c3 |
| FAO | GAUL 2015, first-level boundaries — https://developers.google.com/earth-engine/datasets/catalog/FAO_GAUL_2015_level1 |
| Google Earth Engine | Raster processing platform — Gorelick et al. (2017), https://doi.org/10.1016/j.rse.2017.06.031 |

The development hindcast reference years are 2001–2016; the forecast system is System 5 for target seasons 2017–2022 and System 51 for 2023–2025. Target months are April–October (forecast month 2, initialisation in preceding month). Historical hindcast ensemble means are calculated over 25 hindcast members. The archived forecast fields are ensemble means. Daily-scale data are not analysed.

The files in `preprocessing/common_support/upload/` and `previous/` are the original inputs used in the development common-support builder. The zip in `previous/` is the earlier Phase 6 intermediate archive required by that builder, not a separate study submitted with this manuscript. The common-support analysis replaces the older class-specific weather variables with state-level weather variables based on common fixed coverage. The prior vegetation input table is preserved. The 2025 evaluation uses a separate archived protocol and fitted models.

The monthly combined vegetation CSV and the 2025 GEE vegetation CSV are archived zonal outputs, not MODIS rasters. Full-source raster downloads are not included. The archived GEE scripts document extraction; running them requires Earth Engine access, current source availability and appropriate date ranges. No original GAUL boundary geometries are distributed in this package.

Source products are subject to the providers' terms. Copernicus data attribution guidance: https://confluence.ecmwf.int/spaces/CKB/pages/197704114/How+to+acknowledge+and+cite+a+Climate+Data+Store+CDS+catalogue+entry+and+the+data+published+as+part+of+it . GAUL terms are listed in the Earth Engine catalog. Do not infer a license for all included third-party data from the research code. Review the applicable provider terms before public redistribution.
