select
    complaint_id,
    submitted_via,
    date_received,
    date_diff('day', date_submitted, date_received) as time_to_responde,
    state,
    case 
        when product in ('payday_loan,_title_loan,_or_personal_loan','student_loan','vehicle_loan_or_lease','mortgage')
            then 'loans_and_credit'
        when product in ('checking_or_savings_account','credit_card_or_prepaid_card')
            then 'accounts_and_cards'
        when product in ('money_transfer,_virtual_currency,_or_money_service','debt_collection','credit_reporting,_credit_repair_services,_or_other_personal_consumer_reports')
            then 'financial_services'
        else 'other'
    end as product,
    sub_product,
    issue,
    sub_issue,
    company_public_response,
    company_response_to_consumer,
    timely_response
from {{ ref('stg_clean_consumer_complaints') }}
