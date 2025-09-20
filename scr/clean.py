import pandas as pd
from pathlib import Path
import re
import argparse
import unicodedata

try: import duckdb
except Exception: duckdb = None

#------- Utilites --------

def info(msg:str) -> None:
    print(f"[Info] {msg}")

def fail_if_missing(path:Path) -> None:
    if not path.exists():
        raise ValueError(f"Path don't exists {path}")
    
def ensure_path(path:Path) -> None:
    path.parent.mkdir(parents= True, exist_ok= True)

def sanitized_ident(name:str) -> str:
    if not re.fullmatch(f"[A-Za-z_][A-Za-z0-9_]*",name):
        raise ValueError(f"Invalid table name: {name}")
    return name

#--------- Columns Clean --------------

def standarize_columns(df: pd.DataFrame) -> pd.DataFrame:
    def to_snake(name: str) -> str:
        if name is None:
            return""
        s = str(name).strip()
        s = unicodedata.normalize("NFKD",s).encode("ascii","ignore").decode("ascii")
        s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s)
        s = re.sub(r"([A-Z]+)([A-Z][a-z0-9])", r"\1_\2", s)
        s = re.sub(r"([a-zA-Z])([0-9])", r"\1_\2", s)
        s = re.sub(r"([0-9])([a-zA-Z])", r"\1_\2", s)
        s = re.sub(r"[^A-Za-z0-9]+", "_", s)
        s = s.lower()
        s = s.strip()
        s = re.sub(r"_+_","_",s).strip("_")
        return s
    
    out = df.copy()
    raw_cols = ["" if c is None else str(c).strip() for c in out.columns]
    keep_mask = [(c != "") and (c.lower() != "nan") for c in raw_cols]
    out = out.loc[:, keep_mask]
    out = out.replace(r"^\s*$", pd.NA, regex=True).dropna(axis=1, how="all")
    out.columns = [to_snake(c) for c in out.columns]
    return out.reset_index(drop=True)

#--------- Clean data --------------

def clean_consumer_complaints(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    out["complaint_id"] = pd.to_numeric(out['complaint_id'], errors= 'coerce').astype("Int64")
    out = out[out['complaint_id'].notna()]

    out['submitted_via'] = out['submitted_via'].astype(str).str.strip().str.replace(r"\s+","_",regex=True).str.lower()
    out = out[out['submitted_via'].isin(["web","mail","phone","postal_mail","web_referral","fax","referral"])]

    out['date_submitted'] = pd.to_datetime(out['date_submitted'], errors="coerce")
    out = out[out['date_submitted'].notna()]
    out['date_submitted'] = out['date_submitted'].dt.strftime("%Y-%m-%d")
    
    out['date_received'] = pd.to_datetime(out['date_received'], errors="coerce")
    out = out[out['date_received'].notna()]
    out['date_received'] = out['date_received'].dt.strftime("%Y-%m-%d")

    out['state'] = out['state'].astype(str).str.strip().str.lower()
    valid_state = [
    'ny','fl','ca','va','tx','ks','ga','ct','oh','nj','il','mi','nc','pa',
    'wa','in','ma','md','nv','tn','az','mo','dc','id','ms','co','or','mn',
    'ky','ar','nh','nm','ut','sc','de','ok','la','ri','wi','ia','al','me',
    'wv','vt','ne','sd','hi','ak','mt','nd','wy'
    ]
    out = out[out["state"].isin(valid_state)]


    out['product'] = out['product'].astype(str).str.replace(r"\s+","_",regex=True).str.lower()
    out = out[out['product'].notna()]

    out['sub_product'] = out['sub_product'].str.strip().str.replace(r"\s+","_",regex=True).str.lower().str.strip()

    out['issue'] = out['issue'].astype(str).str.strip().str.replace(r"\s+","_",regex=True).str.lower()

    out['sub_issue'] = out['sub_issue'].astype(str).str.strip().str.replace(r"\s+","_",regex=True).str.lower()

    out['company_public_response'] = out['company_public_response'].astype(str).str.strip()
    valid_answer_cpr = [
        "Company has responded to the consumer and the CFPB and chooses not to provide a public response",
        "Company believes the complaint provided an opportunity to answer consumer's questions",
        "Company disputes the facts presented in the complaint",
        "Company believes the complaint is the result of a misunderstanding",
        "Company believes it acted appropriately as authorized by contract or law",
        "Company believes complaint caused principally by actions of third party outside the control or direction of the company"
    ]
    out = out[out["company_public_response"].isin(valid_answer_cpr)]

    out['company_response_to_consumer'] = out['company_response_to_consumer'].astype(str).str.strip()
    valid_answer_crtc = [
        "Closed with explanation",
        "Closed with monetary relief", 
        "In progress",
        "Closed with non-monetary relief",
        "Closed"
    ]
    out = out[out["company_response_to_consumer"].isin(valid_answer_crtc)]

    out['timely_response'] = out['timely_response'].astype(str).str.strip().str.lower()
    out = out[out["timely_response"].isin(["yes","no"])]


    opc_cat = ['submitted_via','state','sub_product','sub_issue',
           'company_public_response','company_response_to_consumer']

    out[opc_cat] = (out[opc_cat].astype('string')
                    .apply(lambda s: s.str.strip().str.lower())
                    .replace({'': pd.NA, 'none': pd.NA, 'nan': pd.NA})
                    .fillna('unknown')) 

    return out.reset_index(drop= True)

# -------------- duckdb --------------------

def save_duckdb(df: pd.DataFrame, db_path: Path, table: str | None = None, mode: str | None = None, layer: str = "clean", ) -> str:
    if duckdb is  None:
        info("DUCKDB no available, omit duckdb")
        return "DUCKDB NO AVAILABLE"
    
    if table is None:
        table = f"{layer}_data"
    else:
        table = sanitized_ident(table)
    
    ensure_path(db_path)
    with duckdb.connect(str(db_path)) as con:
        con.register("df_clean",df)
        if mode == "replace":
            con.execute(f"CREATE OR REPLACE TABLE {table} AS SELECT * FROM df_clean")
        elif mode == "append":
            con.execute(f"CREATE TABLE IF NOT EXISTS {table} AS SELECT * FROM df_clean WHERE 1=0")
            con.execute(f"INSERT INTO {table} SELECT * FROM df_clean")
        else:
            raise ValueError("Mode needs to be 'replace' o 'append'")

    info(f"Tabla {table} in {db_path}")
    return table   

#------------- commands----------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description= "Cleaning csv-raw to csv-clean"
    )

    p.add_argument("--in",dest = "inp", required = True, help= "Path to input data")
    p.add_argument("--out",dest = "out", required = True, help= "Path to output data")
    p.add_argument("--duckdb",dest = "duckdb_path", default = None, help= "Path to save duckdb")
    p.add_argument("--mode",dest = "mode", choices = ['append','replace'], default = "replace" ,help= "Mode duckdb")
    return p.parse_args()


#-------------main------------

def main() -> None:
    args = parse_args()
    inp = Path(args.inp).resolve()
    out = Path(args.out).resolve()

    if not inp.exists():
        raise ValueError(f"Does not exist {inp}")
    if inp.suffix.lower() in (".xlsx", ".xls"):
        df= pd.read_excel(inp)
    else:
        df= pd.read_csv(inp)

    df= standarize_columns(df)
    
    info(f"Previus cleaning | rows= {df.shape[0]} cols= {df.shape[1]}")

    df_clean = clean_consumer_complaints(df)

    info(f"Post cleaning | rows= {df_clean.shape[0]} cols= {df_clean.shape[1]}")
    
    ensure_path(out)
    df_clean.to_csv(out,index= False, encoding= "utf-8-sig")
    info(f"Csv written to: {out}")

    if args.duckdb_path is not None:
        save_duckdb(
            df_clean,
            db_path= Path(args.duckdb_path).resolve(),
            mode= args.mode
        )

    info("END")

if __name__ == "__main__":
    main()