# tests/test_clean_mid.py
import re
import pandas as pd
import pytest
from clean import standarize_columns, clean_consumer_complaints

# ------- VALUES VALID -----
VALID_SUBMITTED_VIA = {"web","mail","phone","postal_mail","web_referral","fax"}
VALID_COMPANY_RESPONSE_TO_CONSUMER = {
    "Closed with explanation",
    "Closed with monetary relief",
    "In progress",
    "Closed with non-monetary relief",
    "Closed",
}
VALID_COMPANY_PUBLIC_RESPONSE = {
    "Company has responded to the consumer and the CFPB and chooses not to provide a public response",
    "Company believes the complaint provided an opportunity to answer consumer's questions",
    "Company disputes the facts presented in the complaint",
    "Company believes the complaint is the result of a misunderstanding",
    "Company believes it acted appropriately as authorized by contract or law",
    "Company believes complaint caused principally by actions of third party outside the control or direction of the company",
}

# --------------- Fixtures  ---------------
@pytest.fixture
def df_raw_min():
    return pd.DataFrame({
        "Complaint ID ": [1, "bad", 3],
        "Date Received": ["2024-01-10", "bad", "2024/02/02"],
        "Date Submitted": ["2024-01-08", "2024-01-09", ""],
        "Submitted via": ["Web", "Invalid", "Mail"],
        "State": ["CA", "TX", "ny"],
        "Product": ["Credit card", None, "Mortgage"],
        "Sub-product": ["Rewards", "", "Refinance"],
        "Issue": ["Late fee", "Other", "APR"],
        "Sub-issue": ["Charges", "", "Rate"],
        "Company public response": [
            "Company has responded to the consumer and the CFPB and chooses not to provide a public response",
            "bad",
            "Company believes the complaint provided an opportunity to answer consumer's questions",
        ],
        "Company response to consumer": [
            "Closed with explanation",
            "Closed",
            "Closed",
        ],
        "Timely response?": ["Yes", "bad", "No"],
    })

@pytest.fixture
def df_std(df_raw_min):
    return standarize_columns(df_raw_min)

@pytest.fixture
def df_clean(df_std):
    return clean_consumer_complaints(df_std)

# ---------- Tests --------------

def test_standardize_required_columns_and_snake(df_std):
    required = {
        "complaint_id","date_received","date_submitted","submitted_via","state",
        "product","sub_product","issue","sub_issue",
        "company_public_response","company_response_to_consumer","timely_response"
    }
    assert required.issubset(df_std.columns)
    assert all(re.fullmatch(r"[a-z_][a-z0-9_]*", c) for c in df_std.columns)

def test_complaint_id_numeric_notna_dtype(df_clean):
    assert "complaint_id" in df_clean.columns
    assert df_clean["complaint_id"].notna().all()
    assert str(df_clean["complaint_id"].dtype) == "Int64"

def test_dates_are_yyyy_mm_dd(df_clean):
    assert df_clean["date_received"].str.match(r"\d{4}-\d{2}-\d{2}").all()
    assert df_clean["date_submitted"].str.match(r"\d{4}-\d{2}-\d{2}").all()

def test_allowed_categories_min(df_clean):
    assert set(df_clean["submitted_via"].unique()).issubset(VALID_SUBMITTED_VIA)
    assert df_clean["timely_response"].isin({"yes","no"}).all()

def test_company_responses_allowed(df_clean):
    assert set(df_clean["company_response_to_consumer"].unique()).issubset({s.lower() for s in VALID_COMPANY_RESPONSE_TO_CONSUMER})
    assert set(df_clean["company_public_response"].unique()).issubset({s.lower() for s in VALID_COMPANY_PUBLIC_RESPONSE})

def test_normalization_basic(df_clean):
    for col in ["submitted_via","product","sub_product","issue","sub_issue","state","timely_response"]:
        assert col in df_clean.columns
        assert df_clean[col].apply(lambda x: isinstance(x, str)).all()
        assert df_clean[col].str.lower().equals(df_clean[col])

def test_filters_invalid_rows(df_std, df_clean):
    assert len(df_clean) < len(df_std)
