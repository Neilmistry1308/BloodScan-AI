import os
import pandas as pd
# pyrefly: ignore [missing-import]
import pyreadstat

COLUMN_RENAME_MAP = {
    'SEQN':     'Patient_ID',
    'LBXWBCSI': 'WBC_Count',
    'LBXLYPCT': 'Lymphocyte_Percent',
    'LBXMOPCT': 'Monocyte_Percent',
    'LBXNEPCT': 'Neutrophil_Percent',
    'LBXEOPCT': 'Eosinophil_Percent',
    'LBXBAPCT': 'Basophil_Percent',
    'LBDLYMNO': 'Lymphocyte_Count',
    'LBDMONO':  'Monocyte_Count',
    'LBDNENO':  'Neutrophil_Count',
    'LBDEONO':  'Eosinophil_Count',
    'LBDBANO':  'Basophil_Count',
    'LBXRBCSI': 'RBC_Count',
    'LBXHGB':   'Hemoglobin',
    'LBXHCT':   'Hematocrit',
    'LBXMCVSI': 'Mean_Cell_Volume',
    'LBXMC':    'Mean_Cell_Hgb_Conc',
    'LBXMCHSI': 'Mean_Cell_Hemoglobin',
    'LBXRDW':   'RBC_Distribution_Width',
    'LBXPLTSI': 'Platelet_Count',
    'LBXMPSI':  'Mean_Platelet_Volume',
    'LBXNRBC':  'Nucleated_RBC',
}


def load_and_clean_xpt(xpt_path: str, output_csv_path: str) -> pd.DataFrame:
    df, _ = pyreadstat.read_xport(xpt_path)
    df = df.rename(columns=COLUMN_RENAME_MAP)
    keep = [v for v in COLUMN_RENAME_MAP.values() if v in df.columns]
    df = df[keep]
    
    # Cleaning: Drop rows that are missing more than 50% of the CBC features
    cbc_features = [v for k, v in COLUMN_RENAME_MAP.items() if k != 'SEQN']
    threshold = len(cbc_features) * 0.5
    original_len = len(df)
    df = df.dropna(thresh=int(threshold), subset=cbc_features)
    
    print(f"[data_loader] Dropped {original_len - len(df)} rows with excessive missing data.")
    
    os.makedirs(os.path.dirname(output_csv_path), exist_ok=True)
    df.to_csv(output_csv_path, index=False)
    print(f"[data_loader] Saved {len(df)} rows -> {output_csv_path}")
    return df


if __name__ == '__main__':
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    xpt  = os.path.join(base, 'data', 'raw', 'CBC_L.xpt')
    csv  = os.path.join(base, 'data', 'processed', 'cbc_clean.csv')
    df   = load_and_clean_xpt(xpt, csv)
    print(df.head())
    print("Shape:", df.shape)
