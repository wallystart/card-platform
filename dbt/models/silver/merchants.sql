select merchant_id, name, mcc, country, currency, acquirer_id, is_client
from {{ bronze('entities/merchants') }}
