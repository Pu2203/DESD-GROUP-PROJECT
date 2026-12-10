mkdir python
cd python
python3 -m venv venv
source venv/bin/activate
python -m pip install "camunda-orchestration-sdk==9.0.6"
python -c "from camunda_orchestration_sdk import CamundaAsyncClient; print('Camunda SDK OK')"
source ./DESD-22-IncidentRegistration-env.sh
export CAMUNDA_REST_ADDRESS="${ZEEBE_REST_ADDRESS:?Lack of REST Address}"
export CAMUNDA_AUTH_STRATEGY=OAUTH

IncidentRegistrationReporterG22 - Reporter
IncidentRegistrationWorkflowG22 - Workflow