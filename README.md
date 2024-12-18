Repository which contains code for generating dataset from vector data. In particular, this code
has been used to create the CropRot labeled dataset [![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.13880014.svg)](https://doi.org/10.5281/zenodo.13880014)

This code contains script to rasterize shapefile onto openeo S2 data (netcdf format).
In particular this code provide:
- a script to rasterize polygons given S2 satellite Image Time Series.
- a pipeline to extract the crop sequential label and rasterize them

# Open CroRot data
CropRot data are available at: [https://zenodo.org/records/13880014](https://zenodo.org/records/13880014)
To understand how CropRot data are stored, refer to this notebook: `./notebook/open_Croprot.ipynb`

# Creation of crop change detection dataset
The labels used are the one provided in RPG Explorer: [https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/NPP6YM](https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/NPP6YM)
The notebook Change_Detection_PASTIS is used to create the a vector file with the wanted labels on specific ROIs
1. Download the required labels on the website. They are sorted per department
2. Filter out the label you want (use the notebook) on specific ROIs
   a. The label explanation are provided in the ListCulture.tab on the RPGExplorer website.
You can use it get the ID of the label you want. The label used in their vector file is the one located in the
`Nom de la séquence` column. Be careful a same class can have various` Nom de la Séquence` code
   b. Modify the notebooks to your need.
3. Rasterize with `rasterize_cd.py`
