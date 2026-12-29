-- Transferencias on-chain; el lote se lee del memo `settlement:<batch_id>`.
select
    tx_hash,
    cast(block_ts as timestamp) as block_ts,
    cast(cast(block_ts as timestamp) as date) as block_date,
    block_number,
    amount_units,
    decimals,
    from_wallet,
    to_wallet,
    memo,
    case when memo like 'settlement:%' then substr(memo, 12) end as batch_id
from {{ bronze('usdc_transfers') }}
