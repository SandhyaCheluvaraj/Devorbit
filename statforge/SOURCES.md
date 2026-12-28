# Research source inspection

Read-only SQLite inventory at implementation time. Timestamps and dates are stored as text. The ingest service uses the database directly. CSV files are local reference inputs only.

## departments (4 rows)

department_id TEXT, department_name TEXT, site TEXT


## users (20 rows)

user_id TEXT, name TEXT, email TEXT, department_id TEXT, role TEXT, status TEXT, created_at TEXT, is_synthetic INTEGER

* department_id links to departments.department_id

## role_permissions (6 rows)

role TEXT, read_scope TEXT, allowed_actions TEXT


## clients (5 rows)

client_id TEXT, client_name TEXT, type TEXT, status TEXT, contact_email TEXT


## products (5 rows)

product_id TEXT, description TEXT, material_class TEXT, status TEXT


## instruments (8 rows)

instrument_id TEXT, instrument_type TEXT, site TEXT, status TEXT, last_check_date TEXT


## campaigns (10 rows)

campaign_id TEXT, campaign_name TEXT, department_id TEXT, product_id TEXT, client_id TEXT, objective TEXT

* client_id links to clients.client_id
* product_id links to products.product_id
* department_id links to departments.department_id

## experiments (100 rows)

experiment_id TEXT, campaign_id TEXT, experiment_name TEXT, product_id TEXT, department_id TEXT, client_id TEXT, material_lot_id TEXT, owner_id TEXT, analyst_id TEXT, start_date TEXT, completion_date TEXT, execution_status TEXT, review_status TEXT, predicted_yield_pct REAL, actual_yield_pct REAL, yield_gap_pp REAL, actual_ph REAL, moisture_pct REAL, deviation_id TEXT, visibility TEXT, sample_count INTEGER, observation_count INTEGER

* analyst_id links to users.user_id
* owner_id links to users.user_id
* client_id links to clients.client_id
* department_id links to departments.department_id
* product_id links to products.product_id
* campaign_id links to campaigns.campaign_id

## work_orders (100 rows)

work_order_id TEXT, experiment_id TEXT, client_id TEXT, assigned_analyst_id TEXT, department_id TEXT, created_date TEXT, due_date TEXT, completed_date TEXT, status TEXT, quality_disposition TEXT, priority TEXT

* department_id links to departments.department_id
* assigned_analyst_id links to users.user_id
* client_id links to clients.client_id
* experiment_id links to experiments.experiment_id

## samples (500 rows)

sample_id TEXT, experiment_id TEXT, work_order_id TEXT, sample_name TEXT, material_lot_id TEXT, department_id TEXT, collection_date TEXT, received_date TEXT, storage_location TEXT, sample_status TEXT, analyst_id TEXT

* analyst_id links to users.user_id
* department_id links to departments.department_id
* work_order_id links to work_orders.work_order_id
* experiment_id links to experiments.experiment_id

## analytical_results (1,500 rows)

result_id TEXT, sample_id TEXT, experiment_id TEXT, work_order_id TEXT, test_name TEXT, result_value REAL, unit TEXT, mock_lower_limit INTEGER, mock_upper_limit REAL, result_flag TEXT, instrument_id TEXT, analyst_id TEXT, tested_date TEXT, replicate_count INTEGER

* analyst_id links to users.user_id
* instrument_id links to instruments.instrument_id
* work_order_id links to work_orders.work_order_id
* experiment_id links to experiments.experiment_id
* sample_id links to samples.sample_id

## deviations (41 rows)

deviation_id TEXT, experiment_id TEXT, department_id TEXT, opened_date TEXT, category TEXT, description TEXT, assessment TEXT, action TEXT, status TEXT, owner_id TEXT

* owner_id links to users.user_id
* department_id links to departments.department_id
* experiment_id links to experiments.experiment_id

## audit_events (400 rows)

event_id TEXT, experiment_id TEXT, actor_id TEXT, event_type TEXT, timestamp TEXT, department_id TEXT

* department_id links to departments.department_id
* actor_id links to users.user_id
* experiment_id links to experiments.experiment_id

## training_observations (5,000 rows)

observation_id TEXT, experiment_id TEXT, sample_id TEXT, campaign_id TEXT, recorded_date TEXT, department_id TEXT, product_id TEXT, material_lot_id TEXT, split TEXT, replicate_no INTEGER, temperature_c REAL, ambient_rh_pct REAL, initial_ph REAL, input_bulk_density_g_ml REAL, input_d50_um REAL, hold_time_min REAL, actual_yield_pct REAL, actual_ph REAL, measured_moisture_pct REAL

* product_id links to products.product_id
* department_id links to departments.department_id
* campaign_id links to campaigns.campaign_id
* sample_id links to samples.sample_id
* experiment_id links to experiments.experiment_id

## prediction_history (100 rows)

prediction_id TEXT, experiment_id TEXT, prediction_date TEXT, model_id TEXT, model_version TEXT, prediction_origin TEXT, predicted_yield_pct REAL, actual_yield_pct REAL, yield_gap_pp REAL, predicted_ph REAL, actual_ph REAL, department_id TEXT, product_id TEXT

* product_id links to products.product_id
* department_id links to departments.department_id
* experiment_id links to experiments.experiment_id

## notes (500 rows)

note_id TEXT, title TEXT, content TEXT, experiment_id TEXT, campaign_id TEXT, sample_id TEXT, product_id TEXT, department_id TEXT, author_id TEXT, visibility TEXT, status TEXT, tags TEXT, created_at TEXT, updated_at TEXT, revision INTEGER, source_type TEXT

* author_id links to users.user_id
* department_id links to departments.department_id
* product_id links to products.product_id
* sample_id links to samples.sample_id
* campaign_id links to campaigns.campaign_id
* experiment_id links to experiments.experiment_id

## documents (30 rows)

document_id TEXT, title TEXT, document_type TEXT, department_id TEXT, visibility TEXT, issued_date TEXT, revision TEXT, experiment_ids TEXT, pdf_path TEXT, markdown_path TEXT, source_type TEXT, synthetic INTEGER

* department_id links to departments.department_id

## CSV sources

* ai-notes/notes.csv (500 rows, 16 columns)
* ai-notes/optional_dirty_import_fixture.csv (33 rows, 16 columns)
* documents/document_manifest.csv (30 rows, 12 columns)
* evaluation/test_cases.csv (43 rows, 8 columns)
* lims/analytical_results.csv (1,500 rows, 14 columns)
* lims/audit_events.csv (400 rows, 6 columns)
* lims/campaigns.csv (10 rows, 6 columns)
* lims/clients.csv (5 rows, 5 columns)
* lims/deviations.csv (41 rows, 10 columns)
* lims/experiments.csv (100 rows, 22 columns)
* lims/instruments.csv (8 rows, 5 columns)
* lims/products.csv (5 rows, 4 columns)
* lims/samples.csv (500 rows, 11 columns)
* lims/work_orders.csv (100 rows, 11 columns)
* prediction/inference_expected.csv (30 rows, 4 columns)
* prediction/inference_inputs.csv (30 rows, 9 columns)
* prediction/prediction_history.csv (100 rows, 13 columns)
* prediction/training_observations.csv (5,000 rows, 19 columns)
* users/departments.csv (4 rows, 3 columns)
* users/role_permissions.csv (6 rows, 3 columns)
* users/users.csv (20 rows, 8 columns)
