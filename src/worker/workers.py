from camunda_orchestration_sdk import ConnectedJobContext

from camunda_orchestration_sdk.models.message_publication_request import MessagePublicationRequest
from camunda_orchestration_sdk.models.message_publication_request_variables import MessagePublicationRequestVariables
from camunda_orchestration_sdk import JobError
from camunda_orchestration_sdk.models.set_variable_request import SetVariableRequest
from camunda_orchestration_sdk.models.set_variable_request_variables import SetVariableRequestVariables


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
    
async def generate_affected_customers(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    
    if variables.get("simulateListFailure") is True:
        await raise_list_generation_error(
            job,
            "Simulated failure while searching for affected customers.",
        )
        
    batch_number = str(variables.get("batchNumber") or "").strip()

    demo_customers = {
        "DEMO-001": [
            "CUSTOMER-001",
            "CUSTOMER-002",
        ],
    }

    affected_customers = demo_customers.get(batch_number, [])

    print(
        f"Customer list generated: "
        f"{len(affected_customers)} customers"
    )

    return {
        "affectedCustomers": affected_customers,
    }

async def generate_relevant_providers(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    batch_number = str(variables.get("batchNumber") or "").strip()

    demo_providers = {
        "DEMO-001": [
            "PROVIDER-001",
        ],
    }

    relevant_providers = demo_providers.get(batch_number, [])

    print(
        f"Provider list generated: "
        f"{len(relevant_providers)} providers"
    )

    return {
        "relevantProviders": relevant_providers,
    }
    
async def generate_affected_items(job: ConnectedJobContext) -> dict:
    variables = job.variables.to_dict()
    batch_number = str(variables.get("batchNumber") or "").strip()

    demo_items = {
        "DEMO-001": [
            "ITEM-001",
            "ITEM-002",
        ],
    }

    affected_items = demo_items.get(batch_number, [])

    print(
        f"Item list generated: "
        f"{len(affected_items)} items"
    )

    return {
        "affectedItems": affected_items,
    }
    
async def send_registration_confirmation(
    job: ConnectedJobContext,
) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")
    reference_number = variables.get("referenceNumber")

    if not report_id or not reference_number:
        raise ValueError("Missing reportId or referenceNumber.")

    confirmation = {
        "reportId": report_id,
        "referenceNumber": reference_number,
        "productName": variables.get("productName"),
        "registrationStatus": "REGISTERED",
    }

    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="incident-registration-confirmed",
            correlation_key=report_id,
            message_id=f"confirmation-{job.element_instance_key}",
            time_to_live=3_600_000,
            variables=MessagePublicationRequestVariables.from_dict(
                confirmation
            ),
        )
    )

    print(f"Registration confirmation sent: {reference_number}")

    result = {
        "registrationStatus": "REGISTERED",
        "listGenerationError": "",
    }

    if variables.get("resolutionAction") == "manual":
        result.update({
            "affectedCustomers": parse_manual_ids(
                variables.get("manualCustomerIds")
            ),
            "relevantProviders": parse_manual_ids(
                variables.get("manualProviderIds")
            ),
            "affectedItems": parse_manual_ids(
                variables.get("manualItemIds")
            ),
        })

    return result
    
async def request_incident_clarification(
    job: ConnectedJobContext,
) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")
    clarification_reason = variables.get("clarificationReason")

    if not report_id:
        raise ValueError("Missing reportId.")

    if not clarification_reason:
        raise ValueError("Missing clarificationReason.")

    message_variables = {
        "reportId": report_id,
        "clarificationReason": clarification_reason,
    }

    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="incident-clarification-required",
            correlation_key=report_id,
            message_id=f"clarification-{job.element_instance_key}",
            time_to_live=3_600_000,
            variables=MessagePublicationRequestVariables.from_dict(
                message_variables
            ),
        )
    )

    print(f"Clarification requested: {report_id}")

    return {}

async def send_corrected_information(
    job: ConnectedJobContext,
) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")

    if not report_id:
        raise ValueError("Missing reportId.")

    message_variables = {
        **variables,
        "reportId": report_id,
        "reviewDecision": None,
        "reportClear": False,
    }

    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="incident-correction-submitted",
            correlation_key=report_id,
            message_id=f"correction-{job.element_instance_key}",
            time_to_live=3_600_000,
            variables=MessagePublicationRequestVariables.from_dict(
                message_variables
            ),
        )
    )

    print(f"Corrected information sent: {report_id}")

    return {}

async def notify_reporter_of_closure(
    job: ConnectedJobContext,
) -> dict:
    variables = job.variables.to_dict()
    report_id = variables.get("reportId")

    if not report_id:
        raise ValueError("Missing reportId.")

    closure_reason = (
        "The report was closed because corrected information "
        "was not received before the deadline."
    )

    message_variables = {
        "reportId": report_id,
        "closureReason": closure_reason,
        "registrationStatus": "CLOSED",
    }

    await job.client.publish_message(
        data=MessagePublicationRequest(
            name="incident-report-closed",
            correlation_key=report_id,
            message_id=f"closure-{job.element_instance_key}",
            time_to_live=3_600_000,
            variables=MessagePublicationRequestVariables.from_dict(
                message_variables
            ),
        )
    )

    print(f"Report closure notification sent: {report_id}")

    return {
        "closureReason": closure_reason,
        "registrationStatus": "CLOSED",
    }
    
async def raise_list_generation_error(
    job: ConnectedJobContext,
    message: str,
) -> None:
    error_variables = {
        "listGenerationError": message,
        "resolutionAction": None,
        "resolutionNotes": "",
        "simulateListFailure": False,
    }

    await job.client.create_element_instance_variables(
        str(job.process_instance_key),
        data=SetVariableRequest(
            variables=SetVariableRequestVariables.from_dict(
                error_variables
            ),
            local=True,
        ),
    )

    raise JobError(
        error_code="LIST_GENERATION_FAILED",
        message=message,
    )
    
def parse_manual_ids(value: str | None) -> list[str]:
    if not value:
        return []

    identifiers = [
        line.strip()
        for line in value.splitlines()
        if line.strip()
    ]

    return list(dict.fromkeys(identifiers))