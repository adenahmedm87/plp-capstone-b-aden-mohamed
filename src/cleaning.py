"""Conservative, reproducible preparation of the Kenya Financial Diaries export."""
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

SOURCE_MD5 = 'ba9f8fc7dbc1806f0828d3c8e57199f2'


def load_source(path):
    """Read the approved local download without rounding long identifiers."""
    path = Path(path)
    digest = hashlib.md5(path.read_bytes()).hexdigest()
    if digest != SOURCE_MD5:
        raise ValueError('Unexpected source version: download the V2.0 CSV specified in data/README.md.')
    return pd.read_csv(path, dtype={'hh_ids': 'string', 'account_ids': 'string',
                                   'trx_id': 'string'}, low_memory=False)


def clean_diaries(raw):
    """Return ({households, events}, log) without imputing financial amounts.

    A row is a recorded diary entry, not necessarily a unique payment. Original
    IDs repeat, so every retained row gets a surrogate key. Exact duplicates
    remain flagged: identical recurring purchases cannot safely be distinguished
    from export duplicates. Activity analysis collapses household/date instead.
    Local pseudonyms are not anonymous data; publish aggregates only.
    """
    df = raw.copy()
    required = {'hh_ids', 'account_ids', 'trx_id', 'trx_date', 'first_trx_date_hh',
                'last_trx_date_hh', 'trx_value_kes', 'trx_family_code',
                'trx_mode_code', 'account_startclose_balance', 'ddd_gift'}
    if missing := required.difference(df.columns):
        raise ValueError(f'Missing columns: {sorted(missing)}')
    log = []
    def record(rule, affected, action):
        log.append({'rule': rule, 'rows_affected': int(affected), 'action': action})

    exact = df.duplicated(keep='first')
    repeated = df['trx_id'].duplicated(keep=False)
    record('Exact duplicate candidates', exact.sum(), 'Retain and flag; test activity-day sensitivity')
    record('Repeated source transaction IDs', repeated.sum(), 'Retain; allocate unique row surrogate')
    for column in ['trx_date', 'first_trx_date_hh', 'last_trx_date_hh']:
        parsed = pd.to_datetime(df[column], format='%d%b%Y', errors='coerce')
        record(f'Parse {column}', parsed.isna().sum(), 'Explicit day-month abbreviation-year; invalid dates quarantined')
        df[column] = parsed
    amount = pd.to_numeric(df['trx_value_kes'], errors='coerce')
    record('Missing or nonnumeric KES value', amount.isna().sum(), 'Retain activity evidence; exclude from value measures')
    record('Zero or negative KES value', amount.le(0).sum(), 'Retain and flag; exclude from positive gross recorded value')
    bounds = df[['hh_ids', 'first_trx_date_hh', 'last_trx_date_hh']].drop_duplicates()
    if bounds.hh_ids.duplicated().any():
        raise ValueError('Conflicting household observation boundaries require review.')
    invalid = (df.hh_ids.isna() | df.trx_date.isna() |
               df.first_trx_date_hh.isna() | df.last_trx_date_hh.isna() |
               (df.trx_date < df.first_trx_date_hh) | (df.trx_date > df.last_trx_date_hh))
    record('Invalid household/date or outside observation boundaries', invalid.sum(), 'Quarantine from analysis; raw source remains unchanged')
    mapping = {value: f'H{i:03d}' for i, value in enumerate(sorted(df.hh_ids.dropna().unique()), 1)}
    df['household_key'] = df.hh_ids.map(mapping)
    balance = df.account_startclose_balance.notna() | df.trx_mode_code.isin([18, 19])
    gifts = df.ddd_gift.eq(1)
    mobile = df.trx_family_code.eq('MOBMNY') | df.trx_mode_code.eq(4)
    record('Opening/closing balance records', balance.sum(), 'Retain with flag; exclude from activity and flow measures')
    record('Research gifts', gifts.sum(), 'Retain with flag; exclude from activity and flow measures')
    events = pd.DataFrame({
        'event_key': np.arange(1, len(df) + 1), 'household_key': df.household_key,
        'event_date': df.trx_date, 'amount_kes': amount,
        'class_code': df.trx_class_code.fillna('Unknown'),
        'family_code': df.trx_family_code.fillna('Unknown'),
        'mode': df.trx_mode_desc.fillna('Unknown'),
        'direction': df.trx_direction.fillna('Not specified'),
        'is_balance': balance, 'is_research_gift': gifts,
        'is_mobile': mobile & ~balance & ~gifts,
        'is_activity': ~balance & ~gifts,
        'amount_missing': amount.isna(), 'nonpositive_amount': amount.le(0),
        'exact_duplicate_candidate': exact, 'source_id_repeated': repeated,
    }).loc[~invalid].copy()
    households = (bounds.assign(household_key=bounds.hh_ids.map(mapping))
                  [['household_key', 'first_trx_date_hh', 'last_trx_date_hh']]
                  .rename(columns={'first_trx_date_hh': 'observation_start',
                                   'last_trx_date_hh': 'observation_end'}))
    households = households.loc[households.household_key.isin(events.household_key)].copy()
    record('Source rows retained', len(events), 'Source identifiers removed from clean tables')
    assert events.event_key.is_unique and households.household_key.is_unique
    assert events.household_key.isin(households.household_key).all()
    return {'households': households, 'events': events}, pd.DataFrame(log)


def quality_audit(raw):
    """Summarise the six dimensions without displaying any household records."""
    amounts = pd.to_numeric(raw.trx_value_kes, errors='coerce')
    parsed = pd.to_datetime(raw.trx_date, format='%d%b%Y', errors='coerce')
    return pd.DataFrame([
        ('Completeness', 'Missing KES values', int(amounts.isna().sum()), 'Do not impute spending; retain valid activity dates'),
        ('Uniqueness', 'Exact duplicate candidates', int(raw.duplicated().sum()), 'Flag; row surrogate and distinct activity days'),
        ('Uniqueness', 'Repeated source IDs: excess rows', int(raw.trx_id.duplicated().sum()), 'Do not assume trx_id is a primary key'),
        ('Validity', 'Unparseable transaction dates', int(parsed.isna().sum()), 'Explicit %d%b%Y parsing'),
        ('Validity', 'Nonpositive KES values', int(amounts.le(0).sum()), 'Possible balances/corrections; no sign reversal'),
        ('Consistency', 'Missing transfer-mode labels', int(raw.trx_mode_desc.isna().sum()), 'Unknown label; no invented payment mode'),
        ('Accuracy', 'External verification unavailable', None, 'Diary self-report cannot be verified against provider logs'),
        ('Timeliness', 'Historical 2012–2013 observations', None, 'Research demonstration; not a current market estimate'),
    ], columns=['dimension', 'issue', 'rows_affected', 'treatment'])
