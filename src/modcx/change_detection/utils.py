from pathlib import Path

import geopandas as gpd
import pandas as pd

from modcx.constant.change_detection import (
    CST_UNKNOW,
    D_RENAME_CLASS,
    DICT_CLASSE_OSO,
)


def open_sequence_rgp(paths: list):
    """
    open list of gkpg from https://entrepot.recherche.data.gouv.fr/dataset.xhtml?persistentId=doi:10.57745/NPP6YM
    :param paths:
    :type paths:
    :return:
    :rtype:
    """
    l_df = []
    for path in paths:
        print(f"Opening {path}")
        assert Path(path).exists(), f"No file at {path}"
        df = gpd.read_file(path, layer="filiation_20_15")
        l_df += [df]
    return pd.concat(l_df)


def filter_df_sequence(
    df: pd.DataFrame, year1: str = "2019", year2: str = "2020"
):
    remove_col = []
    for elem in df.columns.to_list():
        if (
            ("id2" in elem)
            and (elem != f"id{year1}")
            and (elem != f"id{year2}")
        ):
            remove_col += [elem]
    print(f"Wr remove {remove_col}")
    df = df[df.columns.drop(remove_col)]
    df = df[df[f"id{year1}"] != "abs"]
    df = df[df[f"id{year2}"] != "abs"]
    return df


def change_name(name, dict_classe):
    if name in dict_classe.keys():
        return dict_classe[name]

    return CST_UNKNOW


def convert_seq2id(str, idx):
    l_class = str.split("=")[-1].split("->")
    if len(l_class) < -idx:
        return CST_UNKNOW
    return str.split("=")[-1].split("->")[idx]


def create_oso_crop_class(df: pd.DataFrame, year, idx):
    df[f"classe_{year}"] = df["sequences"].apply(
        lambda x: convert_seq2id(x, idx=idx)
    )
    df[f"oso_{year}"] = df[f"classe_{year}"].apply(
        lambda x: change_name(x, D_RENAME_CLASS)
    )
    df[f"oso_name_{year}"] = df[f"oso_{year}"].apply(
        lambda x: change_name(x, DICT_CLASSE_OSO)
    )
    return df
