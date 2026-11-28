from camunda_orchestration_sdk import ConnectedJobContext

from camunda_orchestration_sdk.models.message_publication_request import MessagePublicationRequest
from camunda_orchestration_sdk.models.message_publication_request_variables import MessagePublicationRequestVariables


async def validate_submission(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()

    required_fields = [
        "reporterName",
        "reporterEmail",
        "productName",
        "incidentDescription",
    ]

    missing_fields = [
        field
        for field in required_fields
        if not str(variables.get(field) or "").strip()
    ]

    return {
        "submissionValid": len(missing_fields) == 0,
        "validationErrors": [
            f"Missing required field: {field}"
            for field in missing_fields
        ],
    }

async def send_incident_report(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    report_id = f"INC-{job.process_instance_key}"

    message_variables = {
        **variables,
        "reportId": report_id,
    }

    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="incident-report-submitted",
            correlation_key=report_id,
            message_id=f"submit-{job.element_instance_key}",
            time_to_live=3_600_000,
            variables=MessagePublicationRequestVariables.from_dict(
                message_variables
            ),
        )
    )

    print(f"Incident report sent: {report_id}")

    return {"reportId": report_id}

async def create_incident_report(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")

    if not report_id:
        raise ValueError("Missing reportId.")

    incident_record = {
        "reportId": report_id,
        "productName": variables.get("productName"),
        "problemType": variables.get("problemType"),
        "incidentDescription": variables.get("incidentDescription"),
        "batchNumber": variables.get("batchNumber"),
        "status": "REGISTERING",
    }

    print(f"Incident record created: {report_id}")

    return {
        "incidentRecord": incident_record,
        "reportCreated": True,
    }
    
async def assign_reference_number(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")
    
    if not report_id:
        raise ValueError("Missing reportId.")
    
    reference_number = f"REF-{report_id}"
    
    print(f"Reference number assigned: {reference_number}")

    return {
        "referenceNumber": reference_number,
    }