"""English readiness/report/export layer for the original DXCM project."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import html
import json
import marshal
import platform
import uuid
import numpy as np
import pandas as pd

M05V3_RELEASE = '3.0.0-preparation'


def v3_original_project(override=None):
    def is_project(path):
        return path.name == 'DXCM_Equity_Research' and (path / 'data').is_dir() and (path / 'notebooks').is_dir()
    if override:
        target = Path(override).expanduser().resolve()
        if not is_project(target):
            raise FileNotFoundError('ROOT_OVERRIDE must name the original DXCM_Equity_Research folder containing data and notebooks.')
        return target
    here = Path.cwd().resolve()
    for target in [here, *here.parents, Path.home() / 'Desktop' / 'DXCM_Equity_Research']:
        if is_project(target):
            return target
    raise FileNotFoundError('Place this notebook in C:\\Users\\franklinpeng\\Desktop\\DXCM_Equity_Research\\notebooks, or set ROOT_OVERRIDE to that original project. The English GitHub V1 release is a different project.')


def v3_feature_contract():
    definitions = {
        'search_purchase': 'asinh(prior 05B paired-quarter purchase/search percentage change / 100)',
        'search_use': 'asinh(prior 05B paired-quarter use/search percentage change / 100)',
        'search_competition': 'asinh(prior 05B Dexcom minus Abbott purchase-change gap / 100)',
        'youtube_dxcm_comment_log_count': 'log1p of unique retrieved comment IDs published in the quarter in Dexcom query context',
        'youtube_dxcm_reply_share': 'replies / retrieved comments in that publication cohort; expressions are not people',
        'youtube_dxcm_commented_video_log_count': 'log1p of distinct videos with a retrieved comment in that quarter; not videos first published that quarter',
        'apple_dxcm_review_log_count': 'log1p of unique US storefront review IDs in the latest observed review-version quarter, patient/OTC/legacy patient roles',
        'apple_dxcm_low_rating_share': 'ratings <= 2 / ratings between 1 and 5 in that selected version cohort',
        'apple_dxcm_mean_rating': 'mean of valid 1-5 ratings in that selected version cohort',
        'us_log_yoy': 'latest disclosed US revenue log year-over-year growth at the example origin',
        'international_log_yoy': 'latest disclosed international revenue log year-over-year growth at the example origin',
    }
    return pd.DataFrame([{'family': group, 'feature_name': name, 'definition': definitions.get(name, 'Explicit external definition required'),
        'feature_period_rule': 'Own-origin disclosed financial history' if group == 'financial' else 'Latest complete quarter after declared 45-day alignment delay',
        'source_use_required': True, 'native_history_is_pit': group == 'financial',
        'default_nli_proposals_used': False,
        'coverage_limit': 'Registered retrieved corpus; no platform-population completeness claim' if group in {'apple', 'youtube'} else 'Preserved named source contract'}
        for group, names in M05V3_DEFAULT_FEATURE_GROUPS.items() for name in names])


def v3_readiness(prepared, experiment):
    tasks = prepared.get('tasks', [])
    financial = prepared.get('financial', {})
    bundle = prepared.get('bundle', {})
    engine = bundle.get('manifest', {}).get('engine_manifest', {})
    return pd.DataFrame([{
        'input_status': prepared['status'], 'run_status': experiment['status'],
        'm04_run_id': bundle.get('manifest', {}).get('run_id'),
        'independent_revenue_quarters': financial.get('independent_revenue_quarters'),
        'metadata_records_within_processing_conditions': prepared.get('cohort_input_records'),
        'joint_historical_tasks': sum(t['evaluation_track'] != 'CURRENT_FROZEN_FORECAST_UNSCORED' for t in tasks),
        'joint_current_tasks': sum(t['evaluation_track'] == 'CURRENT_FROZEN_FORECAST_UNSCORED' for t in tasks),
        'point_in_time_qualified_tasks': prepared.get('point_in_time_task_count', 0),
        'text_engine': engine.get('effective_engine'),
        'corpus_semantic_status': engine.get('corpus_semantic_validation'),
        'actual_company_model_fits_this_run': experiment.get('fits_count', 0),
        'new_source_requests': 0, 'paid_requests': 0,
        'app_download_history_imported_by_this_notebook': False,
        'accessory_history_imported_by_this_notebook': False,
        'new_blind_test_claim': False,
    }])


def v3_task_audit(prepared):
    names = ['task_id', 'forecast_origin', 'target_quarter', 'horizon', 'evaluation_track', 'n_train',
             'forecast_steps', 'common_training_sha256', 'digital_lineage_json',
             'all_digital_available_at_own_origin', 'historical_pit_claim']
    return pd.DataFrame([{k: task.get(k) for k in names} for task in prepared.get('tasks', [])], columns=names)


def v3_report(prepared, experiment, cfg):
    status = v3_readiness(prepared, experiment)
    sections = [
        ('Run receipt', status),
        ('Five registered model families', m05v3_model_registry()),
        ('Source-purpose review', prepared.get('source_purpose_review', pd.DataFrame())),
        ('Expected company and product scope', prepared.get('master_scope_coverage', pd.DataFrame())),
        ('Native source coverage audit', prepared.get('source_coverage', pd.DataFrame())),
        ('Matched task availability', v3_task_audit(prepared)),
        ('Historical prediction scores', experiment.get('scores', pd.DataFrame())),
        ('Matched source-removal comparisons', experiment.get('ablation_summary', pd.DataFrame())),
        ('Unscored current forecasts', experiment.get('current', pd.DataFrame())),
        ('Specific task exclusions', prepared.get('exclusions', pd.DataFrame())),
    ]
    md = ['# DXCM V2 — Joint-Source Model Readiness and Experiment', '',
          '**Run mode:** ' + str(cfg.get('RUN_MODE', 'PREPARE')), '',
          '**Status:** ' + experiment['status'], '',
          'This report records the actual input status and any model fits from this run. Preparation is not a new revenue-model result.', '',
          '## Research question', '',
          'Do search, YouTube and Apple observations jointly improve a disclosed-financial revenue forecast, and which improvements survive matched source removal? The resulting revenue distribution is one input to the existing cash-flow and valuation case; it is not a buy probability.', '',
          '## Interpretation contract', '',
          '- The primary outcome is Dexcom US revenue. Global revenue, margins, acquisition costs and valuation require their own reconciled financial bridge.',
          '- The four previous numerical engines are retained; Elastic Net is an additional shrinkage challenger. The v3 digital representation differs from old 05B.',
          '- Use the same matched training quarters, targets and financial anchor for every source variant. No random time split is used.',
          '- The primary digital representation has one training-only component per source and one declared search-by-Apple interaction. Random Forest remains a shallow nonlinear comparator.',
          '- A current cumulative view count is not a historical quarterly view flow. Apple reviews and ratings are not downloads or active users.',
          '- Current selected comment/review-version cohorts have selection and age bias. Retrospective fits are explicitly exploratory, even when dates are chronological.',
          '- Source-purpose eligibility, time eligibility and semantic validation are distinct. Pending source-use flags and unvalidated NLI proposals are not silently promoted.',
          '- Q2 and Q3 2026 were previously inspected. They remain labeled retrospective evaluations, never a new blind test.',
          '- MAE/RMSE/WAPE describe point error. CRPS and interval coverage describe conditional predictive distributions. Small score panels do not establish a calibrated confidence score.', '',
          'No new platform acquisition, cloud inference, vendor signup or paid request is performed by this notebook.', '']
    body = []
    for title, frame in sections:
        md.extend(['## ' + title, ''])
        if frame.empty:
            md.extend(['No rows are available for this section in the current run. Refer to the run receipt and exclusions.', ''])
            body.append('<section><h2>' + html.escape(title) + '</h2><p>No rows in this run. This is not a zero-demand or no-effect result.</p></section>')
        else:
            # Keep the report readable; the complete table is exported separately.
            limited = frame.head(40)
            md.extend(['```text', limited.to_string(index=False), '```',
                       'Complete table exported separately; displayed rows: ' + str(len(limited)) + ' / ' + str(len(frame)) + '.', ''])
            body.append('<section><h2>' + html.escape(title) + '</h2><div class="scroll">' + limited.to_html(index=False, escape=True, border=0) + '</div><p class="caption">Displayed ' + str(len(limited)) + ' of ' + str(len(frame)) + ' rows. Full CSV is included.</p></section>')
    prose = '<p>Evaluate whether digital evidence adds useful prediction beyond disclosed financial dynamics. Preserve the company scope, actual information dates and source-use basis.</p><p>Preparation does not fit a revenue model. A completed exploratory fit still does not establish causality, calibrated investment confidence, or a new blind test.</p>'
    document = '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DXCM V2 Joint-Source Model</title><style>body{margin:0;background:#f3f6fa;color:#162c3d;font:15px/1.6 system-ui,sans-serif}main{max-width:1240px;margin:auto;padding:30px 24px}header,section{background:white;border:1px solid #dbe4eb;border-radius:8px;padding:24px;margin:18px 0}header{border-top:5px solid #137d7b}h1{line-height:1.25;font-size:30px;margin:8px 0}h2{font-size:20px}.kicker{font-size:12px;letter-spacing:1px;color:#426878}.status{padding:12px;background:#edf6f4;border-left:3px solid #137d7b;overflow-wrap:anywhere}.scroll{overflow:auto}table{border-collapse:collapse;font-size:12px;width:100%}th,td{border-bottom:1px solid #dae3ec;text-align:left;padding:9px;vertical-align:top;max-width:450px;overflow-wrap:anywhere}th{background:#edf2f7}.caption{font-size:12px;color:#667e8c}@media(max-width:700px){main{padding:12px}header,section{padding:16px}}</style></head><body><main><header><div class="kicker">RAD PRACTICE · DXCM V2 · MODULE 05 v3</div><h1>Joint-Source Model Readiness and Experiment</h1><div class="status">''' + html.escape(experiment['status']) + '</div>' + prose + '</header>' + ''.join(body) + '</main></body></html>'
    return '\n'.join(md), document


def v3_export(root, prepared, experiment, cfg):
    """Write a new immutable run; never overwrite 04, prior 05/05B or V1."""
    markdown, document = v3_report(prepared, experiment, cfg)
    if not cfg.get('WRITE_EXPORTS', True):
        return {'output_dir': None, 'files_written': 0, 'report_markdown': markdown, 'report_html': document}
    root = Path(root)
    base = root / 'data/processed/m05_multisource_v3'
    base.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '_m05v3_' + uuid.uuid4().hex[:10]
    destination, staging = base / run_id, base / ('.' + run_id + '.partial')
    staging.mkdir()
    files = []
    def record(path, rows=None):
        files.append({'name': path.name, 'bytes': path.stat().st_size, 'sha256': _m05_sha(path), 'rows': rows})
    tables = {
        'M05V3_Readiness': v3_readiness(prepared, experiment),
        'M05V3_Model_Registry': m05v3_model_registry(),
        'M05V3_Feature_Contract': v3_feature_contract(),
        'M05V3_Task_Audit': v3_task_audit(prepared),
    }
    for key in ('candidates', 'source_coverage', 'source_exclusions', 'cohort_exclusions', 'exclusions',
                'current_context', 'training_matrix', 'master_scope_coverage', 'source_purpose_review', 'point_in_time_exclusions', 'imported_history_exclusions'):
        tables['M05V3_' + key] = prepared.get(key, pd.DataFrame())
    for key in ('history', 'current', 'scores', 'paired_differences', 'ablation_summary', 'transform_ledger', 'draws'):
        tables['M05V3_' + key] = experiment.get(key, pd.DataFrame())
    for name, frame in tables.items():
        path = staging / (name + '.csv')
        if not len(frame.columns):
            frame = pd.DataFrame(columns=['status'])
        frame.to_csv(path, index=False, encoding='utf-8-sig')
        record(path, len(frame))
    bundle = prepared.get('bundle', {})
    jsons = {
        'M05V3_Experiment_Contract.json': M05V3_EXPERIMENT_CONTRACT,
        'M05V3_Diagnostics.json': experiment.get('diagnostics', {}),
        'M05V3_Imported04_Neural_Status.json': bundle.get('manifest', {}).get('engine_manifest', {}),
        'M05V3_Search_Receipt.json': prepared.get('search_receipt', {}),
        'M05V3_Scope_Contract.json': scope_manifest(),
    }
    for name, value in jsons.items():
        path = staging / name
        path.write_text(json.dumps(v3_jsonable(value), ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')
        record(path)
    for name, content in [('M05V3_Report.md', markdown), ('M05V3_Report.html', document)]:
        path = staging / name
        path.write_text(content, encoding='utf-8'); record(path)
    public_cfg = {key: value for key, value in cfg.items() if not callable(value) and not any(s in key.upper() for s in ('SECRET', 'PASSWORD', 'TOKEN', 'API_KEY'))}
    import scipy, sklearn
    functions = (v3_prepare, v3_prepare_tasks, v3_source_purpose_review, fit_predict_model, run_m05v3_experiment)
    runtime_fingerprint = hashlib.sha256(b''.join(marshal.dumps(f.__code__) for f in functions)).hexdigest()
    manifest = {
        'schema_version': 'M05_MULTISOURCE_V3', 'release_version': M05V3_RELEASE,
        'run_id': run_id, 'export_status': 'COMPLETE', 'analysis_status': experiment['status'],
        'created_at': datetime.now(timezone.utc).isoformat(),
        'forecast_origin': prepared.get('financial', {}).get('forecast_origin'),
        'm04_run_id': bundle.get('manifest', {}).get('run_id'), 'm04_manifest_sha256': bundle.get('manifest_sha256'),
        'registry_hash': REGISTRY_HASH, 'models_fitted': experiment.get('fits_count', 0),
        'new_platform_requests': 0, 'paid_requests': 0, 'upstream_status_modified': False,
        'model_adoption': 'NONE', 'new_blind_test': False,
        'config': public_cfg, 'runtime_functions_sha256': runtime_fingerprint,
        'versions': {'python': platform.python_version(), 'numpy': np.__version__, 'pandas': pd.__version__,
                     'scipy': scipy.__version__, 'sklearn': sklearn.__version__},
        'source_retention': 'Inherited source expiry remains in candidate/current-context tables. New export does not restart retention or authorize reuse.',
        'files': files,
    }
    (staging / 'M05V3_Run_Manifest.json').write_text(json.dumps(v3_jsonable(manifest), indent=2, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    staging.rename(destination)
    # No completed-model pointer is advanced for a plan or a no-task result.
    return {'output_dir': str(destination), 'files_written': len(files) + 1, 'manifest': manifest,
            'report_markdown': markdown, 'report_html': document}
