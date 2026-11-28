# Incident Registration

Python job workers for a Camunda incident registration workflow. The main application validates submissions, publishes incident reports, and creates incident records as process variables. A separate classroom demo adds reference numbers, sample customer/provider/item lookups, local storage, corrections, and closure handling.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Connects to Camunda and starts the three main workers. |
| `workers.py` | Implements submission validation, report publication, and record creation. |
| `requirements.txt` | Declares the supported Camunda SDK dependency range. |
| `test/main.py` | Starts the eleven classroom demo workers. |
| `test/workers.py` | Implements the demo workflow and SQLite storage. |
| `test/demo_data.json` | Contains synthetic lookup data for the demo. |
| `test/test_workers.py` | Contains offline tests for the demo workers. |

## Requirements

- Python 3.13, as used by the current project setup.
- A Camunda cluster with REST API access and OAuth client credentials to run the workers.
- A matching BPMN process and its forms, deployed separately to the same cluster. These assets are not included in this repository.

The current local setup uses `camunda-orchestration-sdk==9.0.6`. The dependency range in `requirements.txt` allows SDK versions `>=9.0.0,<10.0.0`.

## Setup

Run all commands from the repository root. The shell examples use macOS/Linux with Bash or Zsh.

### 1. Create a virtual environment

```sh
python3 -m venv python/venv
source python/venv/bin/activate
python -m pip install -r requirements.txt
```

Verify that the SDK imports successfully:

```sh
python -c "from camunda_orchestration_sdk import CamundaAsyncClient; print('Camunda SDK OK')"
```

### 2. Configure Camunda

Save your Camunda credentials export as `DESD-22-IncidentRegistration-env.sh` in the repository root. If you create the file manually, use the REST address and credentials from your cluster's connection details:

```sh
export ZEEBE_REST_ADDRESS="https://<your-cluster-rest-address>"
export CAMUNDA_CLIENT_ID="<your-client-id>"
export CAMUNDA_CLIENT_SECRET="<your-client-secret>"
```

This example uses the SDK's default Camunda SaaS OAuth settings. If your cluster uses a different OAuth server or audience, also set `CAMUNDA_OAUTH_URL` and `CAMUNDA_TOKEN_AUDIENCE` from its connection details.

Load the file and configure the SDK in the same terminal used to run the workers:

```sh
source ./DESD-22-IncidentRegistration-env.sh
export CAMUNDA_REST_ADDRESS="${ZEEBE_REST_ADDRESS:?Missing Camunda REST address}"
export CAMUNDA_AUTH_STRATEGY=OAUTH
```

The credentials script is excluded by `.gitignore` and must be supplied locally after cloning. Keep actual credentials out of committed files.

### 3. Run the main workers

```sh
python main.py
```

The application checks the cluster connection, starts the workers, and waits for jobs. Keep the terminal open; press **Ctrl+C** to stop.

| Job type | Behavior |
| --- | --- |
| `incident-validate-submission` | Checks `reporterName`, `reporterEmail`, `productName`, and `incidentDescription`; returns `submissionValid` and `validationErrors`. |
| `incident-send-report` | Generates `reportId` as `INC-<process_instance_key>` and publishes `incident-report-submitted`, using the report ID as the correlation key. |
| `incident-create-report` | Requires `reportId`; returns an `incidentRecord` with status `REGISTERING` and sets `reportCreated` to `true`. |

The main workers return the incident record as process variables. They do not write a local database. Starting the application registers workers; deploy and start the matching BPMN process separately.

## Run the classroom demo

With the virtual environment active and Camunda configured, run:

```sh
python -m test.main
```

Run one worker application at a time: the main application and demo share several job types and implement different behavior.

The demo expects these BPMN process IDs:

| Process | ID |
| --- | --- |
| Reporter | `Process_faudniv` |
| Register Incident Workflow | `Process_pnveoij` |

Deploy the matching BPMN process and forms, then start **Reporter** from its start event. Its submission message starts the registration workflow.

Demo behavior includes:

- Required-field and quantity validation, reference assignment, clarification requests, confirmation, and closure messages.
- Synthetic lookup results: `batchNumber = DEMO-001` returns two customers, one provider, and two items. Other batch numbers return empty lists.
- Failure simulation through `simulateListFailure`, such as `customers_once` or `customers_always`. The same suffixes work with `providers` and `items`. A `_once` failure repeats for the same task instance and succeeds on a new subprocess attempt.
- Manual lists supplied through `manualCustomerIds`, `manualProviderIds`, and `manualItemIds` when `resolutionAction` is `manual`. Enter one ID per line.

Demo records are stored in `test/data/reports.sqlite3` by default. To choose another directory, set `INCIDENT_DATA_DIR` before starting the demo:

```sh
export INCIDENT_DATA_DIR="/path/to/local/incident-data"
```

Use synthetic incident details when testing. Stored records can contain submitted personal information; the default data directory and SQLite files are excluded by `.gitignore`.

See [the classroom demo notes](test/README.txt) for form interactions and workflow scenarios. Use the commands in this README to launch the demo and tests from the repository root.

## Run offline tests

With dependencies installed and the virtual environment active:

```sh
python -m unittest -v test.test_workers
```

These tests cover the demo workers using mocked Camunda clients and temporary storage. They require no Camunda credentials or network connection. They do not exercise the root `workers.py` implementation or validate deployed BPMN processes and forms.

## GitHub files

Commit the source code, dependency file, documentation, and synthetic demo fixtures. The `.gitignore` excludes virtual environments, Python caches, the local credentials script, generated SQLite data, logs, and local editor files.
