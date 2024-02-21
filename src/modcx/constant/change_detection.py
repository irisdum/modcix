ALL_SEQ_COL = ["id2015", "id2016", "id2017", "id2018", "id2019", "id2020"]

L_GPKG = [
    "/home/dumeuri/Documents/dataset/change_detection/d14.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d30.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d10.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d61.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d13.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d54.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d70.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d68.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d01.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d50.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d67.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d71.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d69.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d04.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d57.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d88.gpkg",
    "/home/dumeuri/Documents/dataset/change_detection/d84.gpkg",
]

L_GPKG_30UXV = [
    f"/home/dumeuri/Documents/dataset/change_detection/d{dep}.gpkg"
    for dep in (50, 14, 61)
]
L_GPKG_32ULU = [
    f"/home/dumeuri/Documents/dataset/change_detection/d{dep}.gpkg"
    for dep in (54, 57, 88, 68, 67)
]
L_GPKG_31TFM = [
    f"/home/dumeuri/Documents/dataset/change_detection/d{dep}.gpkg"
    for dep in ("71", "01", "69", "39")
]
L_GPKG_31TFJ = [
    f"/home/dumeuri/Documents/dataset/change_detection/d{dep}.gpkg"
    for dep in ("04", "30", "13", "26", "84")
]
DICT_S2_DEP = {
    "30uxv": L_GPKG_30UXV,
    "32ulu": L_GPKG_32ULU,
    "31tfm": L_GPKG_31TFM,
    "31tfj": L_GPKG_31TFJ,
}

CST_UNKNOW = "unknown"
DICT_CLASSE_OSO = dict(
    zip(
        [5, 6, 7, 8, 9, 10, 11, 12, 13],
        [
            "rapeseed",
            "cereal",
            "proteaginous",
            "soybean",
            "sunflower",
            "corn",
            "rice",
            "tuber",
            "grassland",
        ],
    )
)
D_RENAME_CLASS = {
    "colz": 5,
    "CZH": 5,
    "BTH": 6,
    "BDH": 6,
    "ORH": 6,
    "orge": 6,
    "ble": 6,
    "TTH": 6,
    "ORP": 6,
    "PPR": 7,
    "FVL": 7,
    "MPC": 7,
    "soja": 8,
    "SOJ": 8,
    "tournesol": 9,
    "TRN": 9,
    "mais": 10,
    "mais_ensilage": 10,
    "MIS": 10,
    "MIE": 10,
    "riz": 11,
    "RIZ": 11,
    "BTN": 12,
    "PTC": 12,
    "RGA": 13,
    "PTR": 13,
    "LUZ": 13,
    "PPH": 13,
    "pp": 13,
    "pt": 13,
}
