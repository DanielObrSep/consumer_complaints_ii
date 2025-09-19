select
    complaint_id,
    cast(date_submitted as date) as date_submitted,
    cast(date_received as date) as date_received,
    case 
        when lower(submitted_via) in ('web','web_referral','email') then 'internet'
        when lower(submitted_via) in ('referral','phone','postal_mail','fax') then 'not_internet'
        else submitted_via
    end as submitted_via,
    date_received,
    date_submitted,
    state,
    product,
    sub_product,
    issue,
    sub_issue,
    company_public_response,
    company_response_to_consumer,
    CASE 
        WHEN timely_response = 'yes' THEN TRUE
        WHEN timely_response = 'no'  THEN FALSE
        ELSE NULL
    END AS timely_response
from {{ ref('clean_consumer_complaints') }}
